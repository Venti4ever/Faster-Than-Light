function main(config, profileName) {
  if (!Array.isArray(config.proxies) || !Array.isArray(config.rules) ||
      !Array.isArray(config["proxy-groups"])) {
    throw new Error("Expected inline proxies, rules and proxy-groups");
  }
  const groups = config["proxy-groups"];
  const ai = "🎬ai"; // Existing AI-only group. Check before replacing.
  const url = "https://www.google.com/generate_204";
  for (const group of groups) {
    if (["url-test", "fallback"].includes(group.type) && group.url === "http://www.gstatic.com/generate_204") {
      group.url = url;
      group["expected-status"] = 204;
    }
  }
  // Only previously tested routes. Never include the general selector.
  const allowed = ["JP-01", "JP-02", "SG-01", "US-13"];
  // Replace these aliases with your own exact, verified node names.
  // Only allow leaf proxies, never another group or DIRECT.
  const candidates = [];
  for (const label of allowed) {
    const node = (config.proxies || []).find(p => p.name === label ||
      (p.name.startsWith(label+"|") && /^v[0-9]+$/.test(p.name.split("|").slice(1).join("|"))));
    if (node) candidates.push(node.name);
  }
  const policy = candidates.length ?
    {name:ai,type:"fallback",proxies:candidates,url,interval:300,timeout:5000,lazy:false,"expected-status":204} :
    {name:ai,type:"select",proxies:["REJECT"]};
  const pos = groups.findIndex(g => g.name === ai);
  if (pos < 0) groups.push(policy);
  else groups[pos] = policy;
  const domains = [
    "openai.com", "chatgpt.com", "oaistatic.com", "oaiusercontent.com", "codex.app",
    "anthropic.com", "claude.ai", "claude.com", "claudeusercontent.com", "claude.dev", "claudeassets.com",
    "gemini.google.com", "gemini.google", "gemini.gstatic.com", "aistudio.google.com",
    "generativelanguage.googleapis.com", "cloudcode-pa.googleapis.com"];
  const first = domains.map(domain => "DOMAIN-SUFFIX,"+domain+","+ai);
  config.rules = first.concat(config.rules.filter(r => !first.includes(r)));
  return config;
}
