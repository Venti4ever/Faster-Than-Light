# 分流与告警 / Routing and alerts

[中文](../README.md) · [English](../README_EN.md) · [实验结果 / Results](../experiments/failover.csv)

## 使用前先读 / Before use

这是当晚方案的脱敏示例。只适用于把节点直接列在 proxies 数组中的配置。使用隔离副本，先备份当前订阅脚本和选择。**请勿直接覆盖现有配置**。示例会替换同名 AI 组、前置域名规则，并修改所有地址匹配原 HTTP 目标的 url-test 和 fallback 组。组名缺失时会新建，旧的其他组不会自动迁移。域名清单可能遗漏新服务或共享域名。它不能控制绕过代理的应用。

These examples assume inline proxies. Use a test copy and back up your current profile script and selections. The override replaces the named AI group or creates it, prepends domain rules and changes all matching HTTP test groups. Check the rule list for conflicts. Other groups, new domains and apps bypassing the proxy may fall outside this policy.

1. 在 [override.js](override.js) 和 [watch.py](watch.py) 同步修改组名与 allowed 列表。前两个是首选地区，其余依次备用。用实际核对过的节点名，不要填策略组名。允许末尾附加 |v 加数字。示例名找不到节点时 AI 组会拒绝连接。
2. 在 Clash Verge Rev 的订阅脚本副本中合并 main 函数，查看生成的规则和候选顺序。先试普通网页，再检查新建的 AI 连接。回退时恢复原脚本，重新加载原订阅并核对选择。
3. 监测程序可选。仅适配此例的 Windows Clash Verge Rev 配置路径与命名管道。它在本机读取控制密钥，通过本地管道调用内核做 Google HTTPS 检查，可能更新延迟历史。不会上传配置。日志保存在当前用户本地 FTL-Example-Monitor 目录，含节点名，分享前请脱敏。示例不注册登录自启。

Match the group name and allowed list in both files. Use verified node names, preferred pair first. An optional |v followed by digits is accepted. No matches means REJECT. Merge the function into a test profile script, check generated rules and new connections. Restore your previous script and reload to revert.

The optional Windows helper expects the illustrated Verge path and named pipe. It reads the local controller secret, asks the core to probe Google over HTTPS and may update delay history. Local logs include node names. It does not install itself at login. The public examples passed offline tests; the live experiment used the original personal configuration.

## 离线测试 / Offline tests

在仓库根目录运行。Node.js 18+ 和 Windows Python 3.9+。测试不切换系统代理。Run from the repository root. These checks do not change the system proxy.

```sh
node routing/test.cjs
python routing/watch.py --self-test
```

## Windows 可选操作 / Optional on Windows

确认组名及候选一致后执行。依次是单次检查、持续监测和从另一终端停止。Only after adapting both files. Check once, run continuously or request a stop from another terminal.

```sh
python routing/watch.py --check
python routing/watch.py
python routing/watch.py --stop
```
