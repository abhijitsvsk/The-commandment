#!/usr/bin/env node
/**
 * Antigravity Phase 0.1 Node.js Hook Implementation for Latency Comparison
 */

const fs = require('fs');
const path = require('path');
const { performance } = require('perf_hooks');

function main() {
  const args = process.argv.slice(2);
  if (args.includes('--benchmark')) {
    runBenchmarks();
    return;
  }

  let raw = '';
  process.stdin.setEncoding('utf8');
  process.stdin.on('data', chunk => { raw += chunk; });
  process.stdin.on('end', () => {
    try {
      if (!raw.trim()) {
        process.stdout.write('{}\n');
        return;
      }
      const payload = JSON.parse(raw);
      // Generate response
      const out = {};
      if (payload.probe === 'recommendation') {
        out.injectSteps = [{
          ephemeralMessage: "[ROUTER-REC] Selected skill: 'gke-deploy'"
        }];
      }
      process.stdout.write(JSON.stringify(out) + '\n');
    } catch (e) {
      process.stdout.write('{}\n');
    }
  });
}

function runBenchmarks() {
  // Micro-benchmarks inside Node process
  const t0 = performance.now();
  const testObj = { conversationId: "c1", invocationNum: 1, initialNumSteps: 10 };
  const s = JSON.stringify(testObj);
  const p = JSON.parse(s);
  const jsonTime = performance.now() - t0;
  console.log(`JSON Latency: ${jsonTime.toFixed(4)} ms`);
}

main();
