# GitHub Actions：每日热点聚合并邮件发送

该项目通过 GitHub Actions 调用 `https://api.pearktrue.cn/api/dailyhot` 获取 12 个来源的热点新闻，整理为多层级文本并以邮件发送。运行中仅使用内存，不写入持久化文件。

## 数据来源与参数
- API 地址：`https://api.pearktrue.cn/api/dailyhot`
- 请求方式：`GET`
- 请求参数：`title`（可选范围共 12 个）
  - `哔哩哔哩`、`百度`、`知乎`、`百度贴吧`、`少数派`、`IT之家`、`澎湃新闻`、`今日头条`、`微博热搜`、`36氪`、`稀土掘金`、`腾讯新闻`
- 返回：`JSON`，脚本仅提取 `data` 下的 `title` 与 `desc`

## 执行流程
1. 轮询 12 个来源，按 `title` 参数分别请求；每次请求后随机休眠 1–4 秒。
2. 数据整理：仅保留 `title` 和 `desc` 字段，形成干净列表。
3. 数据组合：最终按来源组织为多层级结构（邮件文本分段呈现）。
4. 发送邮件：以纯文本发送结果给指定邮箱。

## 使用方法
1. 推送本仓库代码到 GitHub。
2. 在仓库的 `Settings > Secrets and variables > Actions > New repository secret` 中配置以下 Secrets：
   - `SMTP_HOST`：SMTP 服务器地址（如 `smtp.gmail.com`）
   - `SMTP_PORT`：SMTP 端口（`587` 对应 `starttls`，`465` 对应 `ssl`）
   - `SMTP_USERNAME`：SMTP 登录用户名（邮件账号）
   - `SMTP_PASSWORD`：SMTP 登录密码或应用专用密码
   - `MAIL_TO`：收件人邮箱（多个以逗号分隔）
   - `MAIL_FROM`：发件人邮箱（通常与用户名一致）
   - `MAIL_FROM_NAME`：（可选）发件人显示名称
   - `SMTP_SECURE`：（可选）`starttls` 或 `ssl`，默认 `starttls`
   - `MAIL_SUBJECT_PREFIX`：（可选）邮件主题前缀，默认 `每日热点`

3. 工作流触发
   - 手动触发：在仓库 `Actions` 选项卡选择 `Daily Hot News` 工作流，点击 `Run workflow`。
   - 定时触发：当前设定为每天 `08:00 UTC` 运行（见 `.github/workflows/dailyhot.yml` 的 `cron`），如需调整时区或时间段请修改该设置。

## 代码结构
- `scripts/dailyhot.py`：实现请求、随机休眠、数据清洗、组合与邮件发送。
- `.github/workflows/dailyhot.yml`：工作流定义，安装依赖并运行脚本。

## 备注
- 邮件发送使用 `smtplib`，不依赖外部邮件 Action。
- GitHub Actions 运行器禁止使用 SMTP 25 端口，请改用 `587`（`starttls`）或 `465`（`ssl`）。脚本已内置自动回退到可用端口与协议。
- 如需自定义 API 地址，可在仓库或工作流环境中设置 `DAILYHOT_API_URL`。
- 若某来源请求失败或返回空数据，邮件中该来源段落会显示“无数据或请求失败”。