// NV pulse sequencer for tapeout option A (ADAMAS design, proposed; simulated only).
// One clock period is one timing step. The sequencer repeats one shot forever while run is high:
//   laser on for INIT steps (the first WIN steps are the signal window, the last WIN the reference window),
//   laser off for WAIT steps, then the microwave program of the chosen mode, then the next shot's laser pulse
//   reads the spin out. Modes: 0 Rabi (MW for TAU), 1 Ramsey (pi/2, TAU, pi/2), 2 echo (pi/2, TAU, pi, TAU, pi/2),
//   3 relaxation (dark wait TAU, no MW).
// With the corpse bit set (echo only, v0.68.0), the echo's pi pulse becomes CORPSE [cummins2003]: 7T about +x, 5T about
//   -x and T about +x with T = PI/3, and the phase output is high during the -x turn (for an off-chip phase flip).
// Parameters are shifted in MSB first, one bit per clock while shift_en is high:
//   corpse, mode[1:0], INIT[15:0], WIN[15:0], WAIT[15:0], PI[15:0], TAU[15:0]  (83 bits).
// The parameters load when shift_en falls, whatever run is doing, and the shot restarts from the laser pulse.
// While run is high, err goes high (and every other output stays low) when a length is zero, 2*WIN > INIT, or PI is
// odd in a mode that needs pi/2 = PI/2 steps, or when corpse is set outside echo mode, PI is not a multiple of 6 or
// 7T does not fit in 16 bits. Lengths are 16-bit; a longer value must be refused by the host.
// The outputs are registered (no decode glitches reach the pads), so each output change appears one step after the
// counter state that makes it.
// The top-level ports follow the Tiny Tapeout template (ui_in, uo_out, uio_*, ena, clk, rst_n).
`default_nettype none
module tt_um_adamas_nvseq (
    input  wire [7:0] ui_in,    // [0] shift_en, [1] shift_data, [2] run
    output wire [7:0] uo_out,   // [0] laser, [1] mw, [2] signal window, [3] reference window, [4] shot sync, [5] err,
                                // [6] phase (-x turn of CORPSE)
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);
  localparam NB = 83;
  reg [NB-1:0] sh;                       // shift register
  reg [NB-1:0] p;                        // latched parameters
  wire shift_en = ui_in[0], shift_data = ui_in[1], run = ui_in[2];

  wire        corpse = p[82];
  wire [1:0]  mode = p[81:80];
  wire [15:0] INIT = p[79:64], WIN = p[63:48], WAIT = p[47:32], PI = p[31:16], TAU = p[15:0];
  wire [15:0] HALF = {1'b0, PI[15:1]};
  wire needs_half = (mode == 2'd1) || (mode == 2'd2);
  wire [15:0] T3 = PI / 16'd3;                                       // CORPSE unit: PI = 3T
  wire [18:0] T7 = {3'b0, T3} * 19'd7;
  wire corpse_bad = corpse && ((mode != 2'd2) || (PI % 16'd6 != 0) || (T7 > 19'd65535));
  wire bad = (INIT == 0) || (WIN == 0) || (WAIT == 0) || (TAU == 0) || ({WIN, 1'b0} > {1'b0, INIT})
             || (needs_half && (PI[0] || PI == 0)) || (mode == 2'd2 && PI == 0) || corpse_bad;

  // Segment table: segment kk -> {phase, laser, mw, last, length}
  // Every value the table reads is an argument: a continuous assignment re-evaluates only when its arguments change.
  function automatic [19:0] seg(input [3:0] kk, input [1:0] md, input [15:0] i0, input [15:0] w0, input [15:0] p0,
                                input [15:0] h0, input [15:0] t0, input c0, input [15:0] u0);
    reg l, m, z, ph; reg [15:0] n;
    begin
      l = 1'b0; m = 1'b0; z = 1'b0; ph = 1'b0; n = t0;
      if (kk == 4'd0) begin l = 1'b1; n = i0; end
      else if (kk == 4'd1) n = w0;
      else case (md)
        2'd0: begin m = 1'b1; n = t0; z = 1'b1; end                       // Rabi
        2'd1: case (kk)                                                      // Ramsey
                4'd2: begin m = 1'b1; n = h0; end
                4'd3: n = t0;
                default: begin m = 1'b1; n = h0; z = 1'b1; end
              endcase
        2'd2: if (!c0) case (kk)                                             // Hahn echo
                4'd2: begin m = 1'b1; n = h0; end
                4'd3: n = t0;
                4'd4: begin m = 1'b1; n = p0; end
                4'd5: n = t0;
                default: begin m = 1'b1; n = h0; z = 1'b1; end
              endcase
              else case (kk)                                                 // Hahn echo with a CORPSE pi
                4'd2: begin m = 1'b1; n = h0; end
                4'd3: n = t0;
                4'd4: begin m = 1'b1; n = u0 * 16'd7; end
                4'd5: begin m = 1'b1; n = u0 * 16'd5; ph = 1'b1; end
                4'd6: begin m = 1'b1; n = u0; end
                4'd7: n = t0;
                default: begin m = 1'b1; n = h0; z = 1'b1; end
              endcase
        default: begin n = t0; z = 1'b1; end                                // relaxation: dark wait
      endcase
      seg = {ph, l, m, z, n};
    end
  endfunction

  reg [3:0]  k;                          // current segment
  reg [15:0] left;                       // steps left in it, from its length down to 1
  reg        active, shift_d;
  reg [6:0]  q;                          // registered outputs
  wire [19:0] now = seg(k, mode, INIT, WAIT, PI, HALF, TAU, corpse, T3),
              nxt = seg(k + 4'd1, mode, INIT, WAIT, PI, HALF, TAU, corpse, T3);

  always @(posedge clk) begin
    if (!rst_n) begin
      sh <= 0; p <= 0; k <= 0; left <= 0; active <= 1'b0; shift_d <= 1'b0;
    end else if (shift_en) begin
      sh <= {sh[NB-2:0], shift_data}; active <= 1'b0; shift_d <= 1'b1;
    end else if (shift_d) begin           // shift_en just fell: load the parameters, restart the shot
      p <= sh; shift_d <= 1'b0; k <= 0; left <= 0; active <= 1'b0;
    end else if (!run || bad) begin
      k <= 0; left <= 0; active <= 1'b0;
    end else if (!active) begin
      active <= 1'b1; k <= 0; left <= INIT;
    end else if (left > 16'd1) begin
      left <= left - 16'd1;
    end else if (now[16]) begin           // last segment: next shot
      k <= 0; left <= INIT;
    end else begin
      k <= k + 4'd1; left <= nxt[15:0];
    end
  end

  wire on = active && run && !bad && !shift_en && !shift_d;
  always @(posedge clk)
    if (!rst_n) q <= 7'b0;
    else q <= {on && now[19],                                // phase: the -x turn of CORPSE
               bad && run && !shift_en && !shift_d,             // err
               on && (k == 0) && (left == INIT),             // sync
               on && now[18] && (left <= WIN),               // reference window: the last WIN steps
               on && now[18] && (left > INIT - WIN),         // signal window: the first WIN steps
               on && now[17], on && now[18]};                // microwave, laser
  assign uo_out[6:0] = q;
  assign uo_out[7] = 1'b0;
  assign uio_out = 8'h00;
  assign uio_oe  = 8'h00;
  wire _unused = &{ena, uio_in, 1'b0};
endmodule
