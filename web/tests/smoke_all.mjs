// Run the headless smoke test on every page of a built site. Usage: node tests/smoke_all.mjs ../site
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), site = path.resolve(process.argv[2] || '../site');
const PAGES = [['index.html', ''], ['labs/qubit.html', 'run'], ['labs/lattice.html', ''], ['labs/heat.html', ''], ['labs/cpu.html', 'stepB*6'],
  ['labs/qec.html', 'noise,dec,mc'], ['labs/fab.html', 'next*3'], ['labs/globe.html', 'play'], ['labs/stack.html', ''], ['labs/transistor.html', ''], ['labs/power.html', ''], ['labs/machine.html', 'xzzx'], ['labs/photon.html', 'go,many'], ['labs/wafer.html', 'rain,useK'], ['labs/addressing.html', ''], ['build.html', 'go'], ['blueprint.html', ''], ['ideas.html', 'fdom1,fstr1,fall'], ['tapeout.html', 'optB,optA,optB,seq0,seq1,seq3,seq4'], ['talk.html', 'next*3,ovwBtn,mini7,notesBtn,motionBtn,prev,next*9'], ['devices.html', 'nextDev*3,prevDev'], ['devices.html#QDL-04', ''], ['journey.html', 'nextStep*3,lvL2,nextStep*7,lvL3,nextStep*7'], ['labs/bias.html', 'play'], ['labs/entangle.html', 'go,bit1,go,reveal'], ['glossary.html', ''], ['index.html', 'search'], ['confidence.html', 'run'], ['datalab.html', 'loadex'], ['experiments.html', 'step1,tierC,step1'], ['process.html', 'nextB*6,exportB'], ['gallery.html', ''], ['course/index.html', ''], ['course/lesson-1.html', 'quizall'], ['course/lesson-6.html', ''], ['action.html', 'next*3,play,next*5'], ['action.html#g2', 'play'], ['download.html', '']];
let fail = 0;
for (const [p, a] of PAGES) {
  try { console.log(execFileSync(process.execPath, [path.join(HERE, 'smoke.mjs'), site, p, a], { encoding: 'utf8' }).trim()); }
  catch (e) { fail++; console.error(`FAIL ${p}\n${e.stderr || e.message}`); }
}
process.exit(fail ? 1 : 0);
