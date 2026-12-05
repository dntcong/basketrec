Table: So sánh sáu hàm điểm trên cùng tập luật (giá trị tốt nhất mỗi cột in đậm) {#tbl:e5-scoring widths=3.6,3.1,3.1,3.1,3.1 font=11}
| Hàm điểm | NDCG@10 kiểm định | HitRate@10 kiểm định | NDCG@10 kiểm thử | HitRate@10 kiểm thử |
|---|---|---|---|---|
| conf | 0,0772 | 0,1811 | 0,0779 | 0,1798 |
| lift | 0,0453 | 0,1093 | 0,0451 | 0,1065 |
| conf × lift | 0,0734 | 0,1767 | 0,0742 | 0,1768 |
| max w(r) (@eq:score-max) | 0,0775 | 0,1823 | 0,0788 | 0,1814 |
| Σ w(r) (@eq:score-sum) | **0,0795** | **0,1851** | **0,0810** | **0,1817** |
| noisy-OR (@eq:score-noisy-or) | 0,0753 | 0,1766 | 0,0776 | 0,1763 |
