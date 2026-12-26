# 项目长期记忆

- 网站技术栈：Vue 3 + Vite + FastAPI + SQLite；当前后端 `.env` 使用 Supabase PostgreSQL。
- 原生微信小程序位于 `career-ai/miniprogram`，业务接口使用 FastAPI `/api`，默认 `http://127.0.0.1:8000/api`；真机或上线必须改为公网 HTTPS 地址。
- 用户没有企业认证，只要可用的测试版。2026-12-25 已放弃 WorkBuddy 登录和微信官方手机号授权，改为手机号 + 密码注册/登录，密码使用 PBKDF2 哈希，接口使用 JWT。
- 后端 `users` 表保存手机号和密码哈希；`resumes`、`interviews` 增加 `user_id`，所有业务接口按登录用户隔离。
- 小程序不再依赖 WorkBuddy Cloud SDK；云数据库版本已下线。原 Supabase 历史数据不会自动分配用户。
- `AUTH_SECRET` 必须配置为至少 32 位随机字符串，正式部署必须更换本地测试值。
- WorkBuddy 小程序应用 ID：`wbapp_GGI1K1uirbUQmLlLYurejq`。试用版发布服务曾持续失败，尚未完成手机真机验证。
