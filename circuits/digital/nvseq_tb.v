// Testbench for nvseq.v: shifts in one parameter set (from +plusargs), runs SHOTS shots and prints one line per
// output change: "<step> <uo_out[6:0] as binary>". adamas.nvseq compares the lines with its Python timeline.
`timescale 1ns/1ps
module nvseq_tb;
  reg clk = 0, rst_n = 0; reg [7:0] ui = 0;
  wire [7:0] uo, uio_out, uio_oe;
  tt_um_adamas_nvseq dut(.ui_in(ui), .uo_out(uo), .uio_in(8'h00), .uio_out(uio_out), .uio_oe(uio_oe), .ena(1'b1), .clk(clk), .rst_n(rst_n));
  always #1 clk = ~clk;
  integer corpse, mode, init, win, waitn, pi, tau, steps, i, t; reg [82:0] word; reg [6:0] last;
  initial begin
    if (!$value$plusargs("corpse=%d", corpse)) corpse = 0;
    if (!$value$plusargs("mode=%d", mode)) mode = 0;
    if (!$value$plusargs("init=%d", init)) init = 20;
    if (!$value$plusargs("win=%d", win)) win = 4;
    if (!$value$plusargs("wait=%d", waitn)) waitn = 3;
    if (!$value$plusargs("pi=%d", pi)) pi = 4;
    if (!$value$plusargs("tau=%d", tau)) tau = 5;
    if (!$value$plusargs("steps=%d", steps)) steps = 200;
    word = {corpse[0], mode[1:0], init[15:0], win[15:0], waitn[15:0], pi[15:0], tau[15:0]};
    @(negedge clk); @(negedge clk); rst_n = 1;
    for (i = 82; i >= 0; i = i - 1) begin ui[0] = 1; ui[1] = word[i]; @(negedge clk); end
    ui[0] = 0; ui[1] = 0; ui[2] = 1;               // stop shifting and run in the same cycle: the load must not be lost
    @(posedge clk); @(posedge clk); #0.1;          // load edge, then the first registered sample
    last = 7'b1111111;
    for (t = 0; t < steps; t = t + 1) begin
      if (uo[6:0] !== last) begin $display("%0d %b", t, uo[6:0]); last = uo[6:0]; end
      @(posedge clk); #0.1;
    end
    $display("END %0d", steps);
    $finish;
  end
endmodule
