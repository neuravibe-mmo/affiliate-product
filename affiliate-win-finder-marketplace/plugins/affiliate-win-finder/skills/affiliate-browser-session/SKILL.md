---
name: affiliate-browser-session
description: Điều phối Chrome session cho nghiên cứu sàn an toàn, không vượt CAPTCHA hay yêu cầu thông tin đăng nhập.
---

# Affiliate Browser Session

Chỉ dùng Chrome đã đăng nhập của người dùng qua MCP product/seller. Khi login, CAPTCHA hoặc rate-limit cản trở, trả `partial_failure` với hướng dẫn hành động; không xin cookie/token và không bypass bảo vệ nền tảng.
