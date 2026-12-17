# 博主链接查询 Skill

面向千问办公（QwenWork）的本地查询技能。输入博主名字或编号，AI 返回百度网盘链接和提取码。当前收录 830 个编号，保留原表 831 行的可用名字（084 的两个名字对应同一链接），不需要网盘登录、API 密钥或服务器。

## 在千问办公安装

仓库发布后，将下面这段话发送到千问办公：

```text
请把 https://github.com/Yan-dog/blogger-link-lookup 中的 blogger-link-lookup Skill 下载并安装到 ~/.qwenworkcn/skills/blogger-link-lookup，保留仓库中的全部技能文件。安装后用编号 001 运行一次查询，确认能返回链接和提取码。
```

千问办公官方安装说明：https://help.aliyun.com/zh/qwenwork/skills-3

也可下载本仓库全部文件，通过千问办公“扩展 → 技能 → 安装技能”上传技能和辅助文件。只上传 SKILL.md 会缺少查询数据。

## 使用

安装完成后可以发送：

```text
查询 Booty徐莉芝 的网盘链接和提取码
```

之后在该查询对话中直接发送名字，或通过输入框 `/` 选择技能再输入名字。自动触发取决于客户端的技能选择；未触发时明确说“使用 blogger-link-lookup 查询”。

也支持 `001`、`1`、`V001` 等编号。重名或多个匹配时列出候选编号，选择后再返回对应链接。未知名字会明确提示未收录。

## 文件结构

```text
SKILL.md
query.py
bloggers.json
test_query.py
```

查询脚本只使用 Python 3 标准库。在技能目录执行：

```bash
python query.py "001"
python query.py "Booty徐莉芝" --json
python -m unittest -v test_query
```

## 更新记录

编辑 `bloggers.json` 的 `records` 数组，每个编号一条记录：

```json
{"id":"001","name":"名字","aliases":[],"url":"完整网盘链接","password":"配套提取码"}
```

在 `aliases` 中添加已确认的别名即可按别名查询。更新仓库后，已安装用户需要更新本地技能目录才能获得新数据。

查询不会在线检测网盘分享是否仍有效。不存在的编号 182、582、688 未收录。索引来自整理后的工作簿，只包含名字、编号和分享信息，不包含原始图片、视频或账号登录凭证。
