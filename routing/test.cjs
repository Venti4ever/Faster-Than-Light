// Offline tests. Run with Node.js from the repository root.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const source = fs.readFileSync(__dirname + '/override.js', 'utf8');
const apply = require('node:vm').runInNewContext(source + '\nmain');
const approved = ['JP-01|v123', 'JP-02', 'SG-01', 'US-13'];
for (let i = 0; i <= 4; i++) {
  const cfg = {
    proxies: ['HK-01', 'JP-01-other', ...approved.slice(i)].map(name => ({name})),
    'proxy-groups': [
      {name:'AUTO', type:'url-test', proxies:['HK-01'], url:'http://www.gstatic.com/generate_204'},
      {name:'🎬ai', type:'select', proxies:['AUTO']}
    ],
    rules: ['DOMAIN-SUFFIX,example.org,🎬ai','MATCH,AUTO']
  };
  const result = apply(cfg);
  const [general, ai] = result['proxy-groups'];
  assert.equal(general.url, 'https://www.google.com/generate_204');
  assert.equal(general['expected-status'], 204);
  assert.deepEqual(general.proxies, ['HK-01']);
  assert.deepEqual(Array.from(ai.proxies), i < 4 ? approved.slice(i) : ['REJECT']);
  assert.equal(ai.type, i < 4 ? 'fallback' : 'select');
  assert.equal(result.rules.at(-1), 'MATCH,AUTO');
  for (const domain of ['chatgpt.com','claude.ai','gemini.google.com']) {
    assert.ok(result.rules.includes('DOMAIN-SUFFIX,'+domain+',🎬ai'));
  }
  const once = JSON.stringify(result);
  assert.equal(JSON.stringify(apply(result)), once);
}
console.log('Five offline configuration cases passed.');
