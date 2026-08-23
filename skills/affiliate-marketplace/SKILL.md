---
name: affiliate-marketplace
description: Master Model Context Protocol (MCP) server and connector for Shopee, TikTok Shop, review intelligence, and VideoFactory AI video automation across multi-agent workflows.
---

# 🌐 Affiliate Marketplace MCP Connector (`affiliate-marketplace`)
*Thuộc Plugin: **`afflite-master-connector`***

## Overview

**`affiliate-marketplace`** là máy chủ **Model Context Protocol (MCP Server)** chuẩn hoá, cho phép tất cả các AI Agent (Antigravity, Claude Code, Cursor, VideoFactory Backend) tương tác trực tiếp với hệ sinh thái tiếp thị liên kết đa sàn qua 7 native tools:

1. **`search_affiliate_products`**: Tìm kiếm đa sàn, tự động bung từ khóa và chấm điểm Win.
2. **`audit_seller`**: Thẩm định độ uy tín gian hàng (Shopee Mall / TikTok Shop) và tỷ lệ giao hàng.
3. **`extract_product_intelligence`**: Bóc tách 5 SKU từ Select Options và 10+ reviews có video/ảnh.
4. **`get_seed_reviews`**: Lấy reviews hạt giống theo Pain Points làm bằng chứng video.
5. **`create_videofactory_project`**: Tự động tạo thư mục dự án VideoFactory (AIEV) tại `/Volumes/Agency/VideoFactory/video-projects/`.
6. **`generate_video_storyboard`**: Sinh kịch bản 6 cảnh 45s và câu lệnh Veo 3.1.
7. **`query_marketplace_database`**: Truy vấn nhanh SQLite `products.db`.

---

## 🎯 Khi Nào Sử Dụng (Triggers)

* Khi bất kỳ Agent nào cần tìm kiếm sản phẩm, thẩm định gian hàng hoặc tạo video project trong VideoFactory thông qua giao thức MCP.
* Khi kết nối các hệ thống ngoài (Next.js Dashboard, VideoFactory Backend) vào kho dữ liệu SQLite `products.db`.

---

## 💻 Cấu Hình Đăng Ký MCP Server

### Cấu hình Stdio JSON-RPC:
```json
{
  "mcpServers": {
    "affiliate-marketplace": {
      "command": "affiliate-marketplace-mcp"
    }
  }
}
```

### Gọi trực tiếp qua dòng lệnh:
```bash
affiliate-marketplace-mcp
```
