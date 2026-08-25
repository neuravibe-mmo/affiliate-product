/**
 * FastMoss Category Trends — One-Click DevTools Console Auto-Paging Extractor
 * Dán trực tiếp vào Console của tab FastMoss (khi đã đăng nhập tài khoản trả phí)
 * Script sẽ tự động cuộn, cào lần lượt các trang và xuất file fastmoss_category_trends.sql
 */
(async function extractAllCategoryTrends() {
    console.log("🚀 [FastMoss Auto Extractor] Bắt đầu tự động quét dữ liệu các trang...");
    
    const allData = [];
    const maxPages = 10; // Số trang muốn quét
    const sleep = (ms) => new Promise(r => setTimeout(r, ms));

    function parseNum(str) {
        if (!str) return 0;
        let s = String(str).trim().replace(/,/g, '');
        let mult = 1;
        if (s.endsWith('万') || s.includes('万')) { mult = 10000; s = s.replace(/万/g, ''); }
        else if (s.endsWith('亿') || s.includes('亿')) { mult = 100000000; s = s.replace(/亿/g, ''); }
        else if (s.toUpperCase().endsWith('K')) { mult = 1000; s = s.slice(0, -1); }
        else if (s.toUpperCase().endsWith('M')) { mult = 1000000; s = s.slice(0, -1); }
        return Math.round((parseFloat(s) || 0) * mult);
    }

    for (let p = 1; p <= maxPages; p++) {
        console.log(`📄 Đang quét trang ${p}/${maxPages}...`);
        
        // Cuộn mượt để render dữ liệu
        for (let step = 1; step <= 3; step++) {
            window.scrollTo({ top: step * 700, behavior: 'smooth' });
            await sleep(600 + Math.random() * 400);
        }
        window.scrollTo({ top: 0, behavior: 'smooth' });
        await sleep(1500 + Math.random() * 1000);

        // Lấy tất cả hàng trong bảng
        const rows = document.querySelectorAll('tbody tr, .ant-table-tbody > tr, .el-table__body tr');
        let pageCount = 0;

        rows.forEach((tr, idx) => {
            const cells = tr.querySelectorAll('td');
            if (cells.length >= 4) {
                const rank = parseNum(cells[0]?.innerText) || ((p - 1) * 100 + idx + 1);
                const name = cells[1]?.querySelector('a, .name, [class*="title"]')?.innerText?.trim() || cells[1]?.innerText?.trim() || '';
                
                let trendText = cells[2]?.innerText?.trim() || '--';
                let trendDir = 'STABLE';
                if (cells[2]?.querySelector('.anticon-arrow-up, [class*="up"], [style*="green"]') || trendText.startsWith('+')) trendDir = 'UP';
                else if (cells[2]?.querySelector('.anticon-arrow-down, [class*="down"], [style*="red"]') || trendText.startsWith('-')) trendDir = 'DOWN';
                else if (/mới|new/i.test(trendText)) trendDir = 'NEW';

                const heat = parseFloat(cells[3]?.innerText?.replace(/,/g, '') || 0) || 0;
                const imps = parseNum(cells[4]?.innerText);
                const likes = parseNum(cells[5]?.innerText);
                const shares = parseNum(cells[6]?.innerText);
                const comments = parseNum(cells[7]?.innerText);

                if (name) {
                    allData.push({
                        page: p, rank, name, trendDir, trendText, heat, imps, likes, shares, comments
                    });
                    pageCount++;
                }
            }
        });

        console.log(`✅ Trang ${p}: Đã lấy được ${pageCount} danh mục.`);

        // Nhấn nút Next trang
        const nextBtn = document.querySelector('.ant-pagination-next:not(.ant-pagination-disabled), .btn-next:not([disabled]), button[aria-label="next"]');
        if (p < maxPages && nextBtn) {
            console.log("⏳ Nghỉ ngơi chuyển trang (Human pacing)...");
            await sleep(2000 + Math.random() * 2000);
            nextBtn.click();
            await sleep(3000 + Math.random() * 1500);
        } else if (p < maxPages) {
            console.log("ℹ️ Đã đến trang cuối cùng.");
            break;
        }
    }

    console.log(`🎉 Tổng cộng đã trích xuất: ${allData.length} danh mục.`);

    // Tạo file SQL Dump
    let sql = "BEGIN TRANSACTION;\n";
    sql += `CREATE TABLE IF NOT EXISTS category_trend_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crawled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        region TEXT DEFAULT 'VN',
        page_number INTEGER,
        rank_position INTEGER,
        category_name TEXT,
        trend_direction TEXT,
        trend_change_text TEXT,
        heat_index REAL,
        impressions INTEGER,
        likes INTEGER,
        shares INTEGER,
        comments INTEGER
    );\n`;

    allData.forEach(d => {
        const safeName = d.name.replace(/'/g, "''");
        sql += `INSERT INTO category_trend_snapshots (region, page_number, rank_position, category_name, trend_direction, trend_change_text, heat_index, impressions, likes, shares, comments) VALUES ('VN', ${d.page}, ${d.rank}, '${safeName}', '${d.trendDir}', '${d.trendText}', ${d.heat}, ${d.imps}, ${d.likes}, ${d.shares}, ${d.comments});\n`;
    });
    sql += "COMMIT;\n";

    // Tự động tải về file SQL
    const blob = new Blob([sql], { type: 'text/sql' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `fastmoss_category_trends_${new Date().toISOString().slice(0,10)}.sql`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    console.log("💾 Đã tải file fastmoss_category_trends.sql về máy!");
})();
