# How to rebuild everything (29-11-2026)

Work dirs: code in eng/, one dir per region in dxf/<code>/ holding net.dxf (from the project zip) + the files in regions/<code>/.
Feeder lists: regions/<code>/feeders33.json -> feeders33.pkl (json.load then pickle.dump). 13.8 lists come from enum138u.py.

1. Fonts: python3 make_font.py (in eng/).
2. Prepare each region: ./prep.sh dxf/<code> [scale] [SGAP]
   r33 1 | u33 0.25 0.07 | m33 1 | q33 1 | r138 1 | u138 2.4 | m138 1
3. Lists
   - 33: MODE=b enum33.py (Buraidah, then add QM17/18-2 by hand: breaker = box at 75.167,74.95),
         MODE=m enum33.py (Mithnab; then riser starts: cands = 3 lowest points of the riser under each breaker),
         MODE=m DXMAX=1.2 enum33.py (Qaba, drop GT1/GT2). Unaizah list is hand made (regions/u33/feeders33.json).
   - 13.8: enum138u.py <dir> <dir>/feeders138.pkl
4. Checks (all must be clean, only known nonet left)
   - 33: [env] check33.py <dir> ; classify33.py <dir>
   - 13.8: [DECOR=1 for u138] check138r.py <dir> ; classify138r.py <dir>
5. Selection + PDFs: [env] batch_sel.py <dir> 33|138 ; batch_pdf.py <dir> 33|138 <out>/<code> 11-2026
5b. Region maps (whole network, for the site preview): region_map.py <dir> /home/claude/out/maps/<map>.pdf with MINH=0.05 and the region env; JPG = pdftoppm -r 36 -jpeg -singlefile. Map names: r33 brauda, r138 buraydah138, u33 uniza, u138 uniza138, m33 muzinb, m138 muzinb138, q33 qaba33.
   PDFs use Type3 text (PDFFONT default 3): the only kind the site preview (pdf.js) shows correctly, Arabic included.
6. Site: [OUT=<pdf dir>] build_site.py -> site/ (index.html + img + pdf). Upload site/ to GitHub IbrOthman/feeders (Pages).

Region env:
- u33: SMRTLEFT=1 TINYSKIP=0.02 NEARJOIN=0.1 UBLOCK=65,33,3355 (UBLOCK = BUS B lines + SCECO border, entity indexes of this DXF)
- m33: STRISER=1 DOTDATA=1 NOCROSS="221.225,47.753;219.684,47.753"
- u138: DECOR=1
- others: nothing

Results 28-11 files: r33 97/97, u33 14/14, m33 22/23 (MB10 nonet), q33 4 (AW1/5/10/12 pulled from Buraidah),
r138 521 + 10 nonet (8857), u138 153 + 1 (S1275 7804), m138 16. pdfcheck 0 fails. 823 PDFs on the site.

New exceptions for the 28-11 files (all = yellow dot on a unit port / hop never connects):
- r33: 4C0A1/4C0A0 (RMU 80896, QW8-60A), 4C083/4C07C (RMU 80898), 4AF2B/4C0CD (unit 75972) -> QW6/QW8 were joined.
- u33: rebuilt (old file lost): 22097/21F8C (RMU 64538, UZ3|UZ13), 2371E/21948 (new red box on hop, UZW6|UZW9),
  1EC34/2328A (SCECO bus block, UZ8 stops at the dot), conduct_box SCECO station for UZ8.
graph2 SGAP was lost and rewritten; it changes nothing on Unaizah (NEARJOIN covers the S gaps), checked.
