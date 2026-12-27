# DIAG-RC-U3-3-B2：compose 標題／副標／註腳底線字面改 Unicode；2016-3 標註避框（僅排版，數值不動）
import sys
from pathlib import Path
R=Path(sys.argv[1])/"RC/raw/solutions"
def fix(q, reps):
    p=R/q/"figs"/f"gen_{q}.py"; t=p.read_text(encoding="utf-8")
    for a,b in reps:
        assert t.count(a)==1,(q,a,t.count(a)); t=t.replace(a,b)
    p.write_text(t,encoding="utf-8"); print("ok",q)
fix("RC-2004-4",[
 ('sub=f"1.2D＋1.6L：P_u＝{PU4:.0f} tf；k＝1.0、ℓu＝530 cm；現行慣例單曲率 M_1/M_2＜0"','sub=f"1.2D＋1.6L：Pu＝{PU4:.0f} tf；k＝1.0、ℓu＝530 cm；現行慣例單曲率 M₁/M₂＜0"'),
 ('note=f"設計值：P_u＝{PU4:.0f} tf、M_ux＝','note=f"設計值：Pu＝{PU4:.0f} tf、Mux＝'),
 ("、M_uy＝{SY4['Mc']:.1f} tf·m（柱頂斷面","、Muy＝{SY4['Mc']:.1f} tf·m（柱頂斷面")])
fix("RC-2016-3",[
 ('雙曲度 C_m 與 δns≥1.0（現行無 0.4 下限）"','雙曲度 Cm 與 δns≥1.0（現行無 0.4 下限）"'),
 ('sub=f"P_u＝{PU:.0f} tf、EI＝0.25E_cI_g、','sub=f"Pu＝{PU:.0f} tf、EI＝0.25EcIg、'),
 ('note=f"現行主線 M_c＝{MC_NEW:.1f} tf·m；照考卷舊式 C_m≥0.4','note=f"現行主線 Mc＝{MC_NEW:.1f} tf·m；照考卷舊式 Cm≥0.4'),
 ('cv.text_px(X(X0) + 4, Y(ymax) + 12, f"本題 P_u/0.75P_c＝{X0:.3f}", 12, color=C["accent"], anchor="start")',
  'cv.text_px(X(X0) - 6, Y(ymax) + 12, f"本題 P_u/0.75P_c＝{X0:.3f}", 12, color=C["accent"], anchor="end")'),
 ('cv.text_px(260, 462,','cv.text_px(260, 454,'),('cv.text_px(260, 486,','cv.text_px(260, 478,'),('cv.text_px(260, 508,','cv.text_px(260, 500,')])
fix("RC-2016-2",[
 ('現行 6d_b 控制（cm）"','現行 6db 控制（cm）"'),
 ('note="攔：沿用 401-100 的 8d_b／24d_bt／30 cm（得 15 cm）；6d_b 誤用頂筋 D29"','note="攔：沿用 401-100 的 8db／24dbt／30 cm（得 15 cm）；6db 誤用頂筋 D29"')])
