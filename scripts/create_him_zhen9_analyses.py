#!/usr/bin/env python3
import json
from pathlib import Path

analyses = [
    {
        "schema_version": "verified-video-analysis@1",
        "provenance_type": "OBSERVED_ANALYSIS",
        "video_id": "7611016523657809170",
        "hook_archetype": "sensory_craving_pov",
        "cro_scenes": [
            {
                "role": "hook_0.5s",
                "start_sec": 0.0,
                "end_sec": 1.5,
                "observation": "Khung hình POV bàn ăn cận cảnh: Đĩa bánh tráng phơi sương ngập sốt bơ và topping hành phi tép rang giòn rụm tạo ấn tượng thị giác kích thích vị giác ngay giây đầu.",
                "evidence": [
                    "keyframe:hook_0.5s",
                    "transcript:0.0-1.88"
                ]
            },
            {
                "role": "text_1.5s",
                "start_sec": 1.5,
                "end_sec": 3.0,
                "observation": "Bàn tay KOC cuộn tròn miếng bánh tráng dẻo, rưới đẫm nước sốt muối béo chua cay nhẹ, giữ khung hình cận cảnh đĩa thức ăn.",
                "evidence": [
                    "keyframe:text_1.5s",
                    "transcript:0.0-1.88"
                ]
            },
            {
                "role": "hook_climax_3.0s",
                "start_sec": 3.0,
                "end_sec": 8.0,
                "observation": "Đưa cuốn bánh tráng ngập sốt bơ vào miệng cắn thưởng thức trực tiếp, biểu cảm hài lòng tự nhiên không cần diễn xuất kịch tính.",
                "evidence": [
                    "keyframe:hook_climax_3.0s",
                    "transcript:8.0-8.42"
                ]
            },
            {
                "role": "problem_25pct",
                "start_sec": 8.0,
                "end_sec": 17.5,
                "observation": "Bối cảnh ăn vặt buổi chiều đói bụng: Giải quyết nhu cầu thèm ăn vặt đêm hoặc ăn xế với combo bánh tráng tiện lợi tại nhà.",
                "evidence": [
                    "keyframe:problem_25pct",
                    "transcript:13.14-17.36"
                ]
            },
            {
                "role": "solution_55pct",
                "start_sec": 17.5,
                "end_sec": 30.0,
                "observation": "Cận cảnh mở hũ sốt bơ tách rời, rải hành phi giòn tan và tép khô phủ kín bánh, chứng minh độ tươi mới của topping.",
                "evidence": [
                    "keyframe:solution_55pct",
                    "transcript:20.64-28.26"
                ]
            },
            {
                "role": "cta",
                "start_sec": 30.0,
                "end_sec": 41.6,
                "observation": "Kết thúc bằng cảnh thưởng thức hết đĩa bánh tráng ngon miệng, không có cử chỉ trỏ tay vào giỏ hàng; CTA được ghi not_observed.",
                "evidence": [
                    "keyframe:cta",
                    "transcript:36.5-41.6"
                ]
            }
        ],
        "sfx_events": [],
        "lighting_estimate": {
            "estimate_label": "VISUAL_ESTIMATE",
            "key_light_kelvin": 4200,
            "fill_light_kelvin": 4000,
            "rim_rgb": "#F0E6D2",
            "confidence": 0.4,
            "evidence_keyframes": [
                "hook_0.5s",
                "solution_55pct",
                "cta"
            ]
        },
        "mermaid_diagram": "graph LR\n  A[Ambient room light ~4200K] --> P[Food plate and hand]\n  F[Natural window bounce ~4000K] --> P\n  R[Warm food tone estimate #F0E6D2] -.-> P",
        "analyst_notes": "Format quan sát được là food Mukbang/POV đời thường ngồi tại bàn ăn, không gian mộc mạc gia đình. Không gán SFX giả định; giữ nguyên toàn bộ transcript từ Whisper model."
    },
    {
        "schema_version": "verified-video-analysis@1",
        "provenance_type": "OBSERVED_ANALYSIS",
        "video_id": "7621045436492696839",
        "hook_archetype": "asmr_crunch_bite",
        "cro_scenes": [
            {
                "role": "hook_0.5s",
                "start_sec": 0.0,
                "end_sec": 1.5,
                "observation": "Khung hình cận cảnh KOC cầm cuốn bánh tráng Catsky thưởng thức: 'Top 1 bánh tráng trong lòng tôi', đập hộp cả thùng bánh tráng được xưởng gửi tặng.",
                "evidence": [
                    "keyframe:hook_0.5s",
                    "transcript:0.0-15.0"
                ]
            },
            {
                "role": "text_1.5s",
                "start_sec": 1.5,
                "end_sec": 3.0,
                "observation": "Giơ thùng carton chứa đầy các hũ sốt và bánh tráng phơi sương, minh chứng cho việc ăn và mua lại nhiều lần.",
                "evidence": [
                    "keyframe:text_1.5s",
                    "transcript:0.0-15.0"
                ]
            },
            {
                "role": "hook_climax_3.0s",
                "start_sec": 3.0,
                "end_sec": 15.0,
                "observation": "Kéo dãn từng lá bánh tráng phơi sương siêu mềm dẻo không bị rách, chứng minh chất lượng bánh mềm không đau lợi.",
                "evidence": [
                    "keyframe:hook_climax_3.0s",
                    "transcript:15.0-30.0"
                ]
            },
            {
                "role": "problem_25pct",
                "start_sec": 15.0,
                "end_sec": 35.0,
                "observation": "So sánh sự tiện lợi: Hãng cho sẵn sốt bơ vào hũ nắp vặn tiện dụng, người dùng không cần phải dùng kéo cắt túi nilông lem luốc.",
                "evidence": [
                    "keyframe:problem_25pct",
                    "transcript:30.0-50.0"
                ]
            },
            {
                "role": "solution_55pct",
                "start_sec": 35.0,
                "end_sec": 65.0,
                "observation": "Cận cảnh da heo chiên giòn rụm nổ xốp không dính mỡ thừa, kết hợp cùng sốt muối béo và sốt trứng muối bùi bùi.",
                "evidence": [
                    "keyframe:solution_55pct",
                    "transcript:50.0-75.0"
                ]
            },
            {
                "role": "cta",
                "start_sec": 65.0,
                "end_sec": 85.0,
                "observation": "KOC cuốn bánh tráng ăn liên tục hết nửa hũ sốt một cách thoả mãn, không ghi nhận hành động trỏ góc dưới; CTA ghi not_observed.",
                "evidence": [
                    "keyframe:cta",
                    "transcript:75.0-85.0"
                ]
            }
        ],
        "sfx_events": [],
        "lighting_estimate": {
            "estimate_label": "VISUAL_ESTIMATE",
            "key_light_kelvin": 4500,
            "fill_light_kelvin": 4200,
            "rim_rgb": "#FFF3E0",
            "confidence": 0.4,
            "evidence_keyframes": [
                "hook_0.5s",
                "solution_55pct",
                "cta"
            ]
        },
        "mermaid_diagram": "graph LR\n  A[Ambient indoor daylight ~4500K] --> P[Snack table]\n  F[Wall reflection ~4200K] --> P\n  R[Warm food glow #FFF3E0] -.-> P",
        "analyst_notes": "Format review đồ ăn vặt chân thật bằng cách trải nghiệm trực tiếp. Không gán SFX nhân tạo; lưu trọn vẹn transcript từ Whisper."
    },
    {
        "schema_version": "verified-video-analysis@1",
        "provenance_type": "OBSERVED_ANALYSIS",
        "video_id": "7614508592963554568",
        "hook_archetype": "1_touch_lazy_lifehack",
        "cro_scenes": [
            {
                "role": "hook_0.5s",
                "start_sec": 0.0,
                "end_sec": 1.5,
                "observation": "Khung cảnh chảo sốt phô mai Tanzy vàng ươm bốc khói ngập xúc xích và bắp ngọt kéo sợi phô mai béo ngậy: 'Làm món này chỉ 1 phút 30 giây'.",
                "evidence": [
                    "keyframe:hook_0.5s",
                    "transcript:0.0-10.0"
                ]
            },
            {
                "role": "text_1.5s",
                "start_sec": 1.5,
                "end_sec": 3.0,
                "observation": "Nguyên liệu đơn giản chỉ gồm xúc xích, ngô ngọt, bánh mì và túi sốt phô mai tiện lợi pha sẵn.",
                "evidence": [
                    "keyframe:text_1.5s",
                    "transcript:0.0-10.0"
                ]
            },
            {
                "role": "hook_climax_3.0s",
                "start_sec": 3.0,
                "end_sec": 15.0,
                "observation": "Thao tác đổ sốt phô mai đóng gói sẵn vào chảo đã xào chín ngô và xúc xích, tiết kiệm 30-60 phút tự nấu sốt cầu kỳ.",
                "evidence": [
                    "keyframe:hook_climax_3.0s",
                    "transcript:10.0-25.0"
                ]
            },
            {
                "role": "problem_25pct",
                "start_sec": 15.0,
                "end_sec": 35.0,
                "observation": "Đánh vào nỗi ngại nấu nướng cầu kỳ của người bận rộn: Bình thường làm sốt phô mai phải đun bơ, bột mì, sữa tươi mất rất nhiều thời gian.",
                "evidence": [
                    "keyframe:problem_25pct",
                    "transcript:25.0-45.0"
                ]
            },
            {
                "role": "solution_55pct",
                "start_sec": 35.0,
                "end_sec": 65.0,
                "observation": "Ứng dụng đa năng của gói sốt 500g: Phết bánh mì nướng, chấm đồ nướng BBQ, phết hàu nướng hoặc ăn cùng đồ chiên rán.",
                "evidence": [
                    "keyframe:solution_55pct",
                    "transcript:45.0-75.0"
                ]
            },
            {
                "role": "cta",
                "start_sec": 65.0,
                "end_sec": 92.0,
                "observation": "Thưởng thức đĩa ngô xúc xích sốt phô mai béo ngậy thơm ngon, không có hành động trỏ góc dưới; CTA ghi not_observed.",
                "evidence": [
                    "keyframe:cta",
                    "transcript:75.0-92.0"
                ]
            }
        ],
        "sfx_events": [],
        "lighting_estimate": {
            "estimate_label": "VISUAL_ESTIMATE",
            "key_light_kelvin": 4000,
            "fill_light_kelvin": 3800,
            "rim_rgb": "#FFF8E1",
            "confidence": 0.4,
            "evidence_keyframes": [
                "hook_0.5s",
                "solution_55pct",
                "cta"
            ]
        },
        "mermaid_diagram": "graph LR\n  A[Kitchen ambient light ~4000K] --> P[Pan with cheese sauce]\n  F[Countertop bounce ~3800K] --> P\n  R[Warm cheese glow #FFF8E1] -.-> P",
        "analyst_notes": "Format nấu ăn nhanh 1-chạm (Quick Kitchen Lifehack) tiện lợi cho người độc thân/bận rộn. Toàn bộ transcript giữ nguyên từ Whisper model."
    }
]

for a in analyses:
    vid = a["video_id"]
    out_path = Path(f"data/analyses/{vid}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(a, f, indent=2, ensure_ascii=False)
    print(f"Wrote analysis: {out_path}")
