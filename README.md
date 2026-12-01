# PersonalAgent Skills

个人 Agent 工作流集合。每个 Skill 放在独立子目录，包含执行说明、配置示例和可复用模板。

## 已收录工作流

| 工作流 | 入口 | 状态 |
| --- | --- | --- |
| 每日新闻汇报与网页制作 | [daily-news-web](skills/daily-news-web/SKILL.md) | 待配置草案 |

## 目录

```text
skills/
└── daily-news-web/
    ├── SKILL.md
    ├── config.example.json
    └── templates/
        ├── brief.md
        └── page.html
```

## 使用

1. 将需要的 Skill 目录交给支持读取 SKILL.md 的 Agent，或直接让 Agent 阅读对应文件。
2. 参考 config.example.json 配置新闻主题、来源、时间和交付方式。
3. 可以说：“使用 daily-news-web，按配置生成今天的新闻简报和网页草稿。”
4. 定时执行、消息推送和网站发布需要宿主环境另行提供与配置。

此版本依据用户明确提出的“每日新闻汇报与网页制作”需求重新整理，未恢复此前任务的具体个人设置。示例参数不代表已确认的用户偏好。上传仓库不会自动启用每日调度。

请在私有环境保存实际配置、令牌和交付渠道信息。仓库内仅保留无凭据的配置示例。
