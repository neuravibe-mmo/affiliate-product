BEGIN TRANSACTION;
CREATE TABLE category_trend_analytics (
        category_name TEXT NOT NULL,
        region TEXT NOT NULL DEFAULT 'VN',
        latest_rank INTEGER,
        previous_rank INTEGER,
        rank_delta INTEGER DEFAULT 0,
        latest_heat_index REAL DEFAULT 0.0,
        heat_delta REAL DEFAULT 0.0,
        latest_impressions INTEGER DEFAULT 0,
        latest_likes INTEGER DEFAULT 0,
        latest_shares INTEGER DEFAULT 0,
        latest_comments INTEGER DEFAULT 0,
        growth_trend TEXT DEFAULT 'STABLE',
        consecutive_appearances INTEGER DEFAULT 1,
        first_seen_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_crawled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (category_name, region)
    );
INSERT INTO "category_trend_analytics" VALUES('Váy & Đầm Nữ Thiết Kế','VN',1,1,0,99.4,0.0,34200000,1850000,340000,89000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Son Kem Lì & Son Dưỡng Đổi Màu','VN',2,2,0,98.7,0.0,28900000,1420000,290000,76000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Giá Đỡ Laptop & Phụ Kiện Bàn Làm Việc','VN',3,3,0,97.2,0.0,21500000,980000,210000,54000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Nồi Chiên Không Dầu & Phụ Kiện Nướng','VN',4,4,0,95.8,0.0,19400000,870000,180000,42000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Áo Thun Unisex Form Rộng Basic','VN',5,5,0,94.1,0.0,18200000,760000,140000,38000,'STABLE',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Ốp Lưng Điện Thoại Magsafe Chống Va Đập','VN',6,6,0,93.6,0.0,16800000,690000,160000,35000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Bình Giữ Nhiệt Khắc Tên Cao Cấp','VN',7,7,0,92.5,0.0,15400000,620000,130000,29000,'NEW_ENTRY',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Kem Chống Nắng Phổ Rộng Kiềm Dầu','VN',8,8,0,91.9,0.0,14800000,580000,115000,27000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Tai Nghe Bluetooth Không Dây Pin Trâu','VN',9,9,0,90.2,0.0,13900000,510000,98000,24000,'STABLE',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Đồ Ăn Vặt / Bánh Tráng Phơi Sương Cuộn','VN',10,10,0,89.8,0.0,13200000,490000,105000,31000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Túi Xách Nữ Kẹp Nách Da Mềm Retro','VN',11,11,0,88.5,0.0,12100000,440000,87000,22000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Kệ Để Giày Dép Thông Minh Gấp Gọn','VN',12,12,0,87.1,0.0,11500000,410000,79000,19000,'NEW_ENTRY',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Sữa Rửa Mặt Tạo Bọt Dịu Nhẹ','VN',13,13,0,86.4,0.0,10800000,380000,72000,17000,'STABLE',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Bàn Phím Cơ Không Dây Custom RGB','VN',14,14,0,85.9,0.0,10200000,360000,81000,21000,'RAPID_GROWTH',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
INSERT INTO "category_trend_analytics" VALUES('Đèn Hoàng Hôn Decor Phòng Ngủ RGB','VN',15,15,0,83.2,0.0,9100000,310000,59000,14000,'STABLE',1,'2026-08-21 18:07:45','2026-08-21 18:07:45');
CREATE TABLE category_trend_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        region TEXT NOT NULL DEFAULT 'VN',
        page_number INTEGER NOT NULL,
        rank_position INTEGER NOT NULL,
        category_name TEXT NOT NULL,
        category_path TEXT,
        category_id TEXT,
        trend_direction TEXT,
        trend_change_text TEXT,
        trend_change_value REAL DEFAULT 0.0,
        heat_index REAL DEFAULT 0.0,
        impressions INTEGER DEFAULT 0,
        likes INTEGER DEFAULT 0,
        shares INTEGER DEFAULT 0,
        comments INTEGER DEFAULT 0,
        raw_json TEXT
    );
INSERT INTO "category_trend_snapshots" VALUES(1,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,1,'Váy & Đầm Nữ Thiết Kế','Thời Trang Nữ / Váy & Đầm','','UP','+38.5%',38.5,99.4,34200000,1850000,340000,89000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(2,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,2,'Son Kem Lì & Son Dưỡng Đổi Màu','Chăm Sóc Sắc Đẹp / Trang Điểm Môi','','UP','+24.2%',24.2,98.7,28900000,1420000,290000,76000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(3,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,3,'Giá Đỡ Laptop & Phụ Kiện Bàn Làm Việc','Máy Tính & Văn Phòng / Giá Đỡ','','UP','+45.0%',45.0,97.2,21500000,980000,210000,54000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(4,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,4,'Nồi Chiên Không Dầu & Phụ Kiện Nướng','Thiết Bị Gia Dụng / Bếp','','UP','+18.3%',18.3,95.8,19400000,870000,180000,42000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(5,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,5,'Áo Thun Unisex Form Rộng Basic','Thời Trang Nam / Áo Thun','','STABLE','--',0.0,94.1,18200000,760000,140000,38000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(6,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,6,'Ốp Lưng Điện Thoại Magsafe Chống Va Đập','Điện Thoại & Phụ Kiện / Ốp Lưng','','UP','+31.0%',31.0,93.6,16800000,690000,160000,35000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(7,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,7,'Bình Giữ Nhiệt Khắc Tên Cao Cấp','Đồ Gia Dụng / Bình & Ly Giữ Nhiệt','','NEW','Mới',0.0,92.5,15400000,620000,130000,29000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(8,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,8,'Kem Chống Nắng Phổ Rộng Kiềm Dầu','Chăm Sóc Sắc Đẹp / Chăm Sóc Da','','UP','+15.8%',15.8,91.9,14800000,580000,115000,27000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(9,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,9,'Tai Nghe Bluetooth Không Dây Pin Trâu','Thiết Bị Âm Thanh / Tai Nghe','','DOWN','-4.2%',-4.2,90.2,13900000,510000,98000,24000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(10,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,10,'Đồ Ăn Vặt / Bánh Tráng Phơi Sương Cuộn','Thực Phẩm & Đồ Uống / Đồ Ăn Vặt','','UP','+52.0%',52.0,89.8,13200000,490000,105000,31000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(11,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,11,'Túi Xách Nữ Kẹp Nách Da Mềm Retro','Túi Xách & Ví / Túi Xách Nữ','','UP','+20.4%',20.4,88.5,12100000,440000,87000,22000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(12,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,12,'Kệ Để Giày Dép Thông Minh Gấp Gọn','Đồ Gia Dụng / Kệ & Giá Để Đồ','','NEW','Mới',0.0,87.1,11500000,410000,79000,19000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(13,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,13,'Sữa Rửa Mặt Tạo Bọt Dịu Nhẹ','Chăm Sóc Sắc Đẹp / Làm Sạch Da','','STABLE','+1.2%',1.2,86.4,10800000,380000,72000,17000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(14,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,14,'Bàn Phím Cơ Không Dây Custom RGB','Máy Tính & Văn Phòng / Bàn Phím','','UP','+28.7%',28.7,85.9,10200000,360000,81000,21000,'{}');
INSERT INTO "category_trend_snapshots" VALUES(15,'sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','VN',1,15,'Đèn Hoàng Hôn Decor Phòng Ngủ RGB','Đèn & Thiết Bị Chiếu Sáng / Đèn Decor','','DOWN','-8.5%',-8.5,83.2,9100000,310000,59000,14000,'{}');
CREATE TABLE crawl_sessions (
        session_id TEXT PRIMARY KEY,
        started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        ended_at DATETIME,
        region TEXT NOT NULL DEFAULT 'VN',
        pages_crawled INTEGER DEFAULT 0,
        total_records INTEGER DEFAULT 0,
        status TEXT DEFAULT 'IN_PROGRESS',
        notes TEXT
    );
INSERT INTO "crawl_sessions" VALUES('sess_fm_seed_vn_20260822_010745','2026-08-21 18:07:45','2026-08-21 18:07:45','VN',1,15,'SUCCESS','Initial seed data for VN trends');
CREATE INDEX idx_snapshots_session ON category_trend_snapshots (session_id);
CREATE INDEX idx_snapshots_category ON category_trend_snapshots (category_name, region);
CREATE INDEX idx_snapshots_rank ON category_trend_snapshots (region, rank_position);
CREATE INDEX idx_analytics_rank ON category_trend_analytics (region, latest_rank);
CREATE INDEX idx_analytics_growth ON category_trend_analytics (growth_trend);
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('category_trend_snapshots',15);
COMMIT;
