"""Generate a clear, simple-language Presentation & Viva Preparation Guide Word Doc (.docx)."""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

OUT_DOCX = Path("z:/Codes/github/Major Project/CrimeLink_Presentation_Viva_Guide.docx")


def set_cell_bg(cell, hex_color):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top=60, bottom=60, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def build_viva_guide():
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    for s in doc.sections:
        s.page_width = Inches(8.27)
        s.page_height = Inches(11.69)
        s.left_margin = Inches(0.9)
        s.right_margin = Inches(0.9)
        s.top_margin = Inches(0.75)
        s.bottom_margin = Inches(0.75)

    def add_h1(txt):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(txt)
        r.font.name = "Calibri"
        r.font.size = Pt(15)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x2F)
        return p

    def add_h2(txt):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(txt)
        r.font.name = "Calibri"
        r.font.size = Pt(12.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x31, 0x5C, 0x3B)
        return p

    def add_p(txt, bold=False, italic=False, size=11, after=5):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(txt)
        r.font.name = "Calibri"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        return p

    def add_bullet(lead, body):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.22
        r1 = p.add_run("• " + lead)
        r1.font.name = "Calibri"
        r1.font.size = Pt(11)
        r1.font.bold = True
        r2 = p.add_run(body)
        r2.font.name = "Calibri"
        r2.font.size = Pt(11)

    # Cover Header
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(4)
    rt = p_title.add_run("CrimeLink: Simple Project Guide & Viva Preparation")
    rt.font.name = "Calibri"
    rt.font.size = Pt(18)
    rt.font.bold = True
    rt.font.color.rgb = RGBColor(0x1E, 0x3A, 0x2F)

    add_p(
        "Team CSE27-408: Kanishk Sigar (2318940) & Devanshi Rawat (2318724) | Mentor: Ms. Shraddha Kaparwan\n"
        "Live Website: https://kanishksigar.me/crimelink/   |   GitHub: https://github.com/KanishkSigar/crimelink",
        italic=True, size=10, after=10
    )

    # 1. Big Picture
    add_h1("1. What Is CrimeLink? (Explain in 30 Seconds)")
    add_p(
        "Say this to the panel if they ask 'What is your project about?':",
        bold=True
    )
    add_p(
        "\"Sir/Ma'am, every day thousands of cyber fraud complaints are filed on India's NCRP 1930 helpline, like digital "
        "arrest scams, fake trading apps, and UPI phishing. Right now, police stations look at each complaint one by one "
        "in isolation. However, fraud gangs reuse the exact same mule bank accounts, UPI IDs, phone numbers, and fake "
        "websites across dozens of victims in different states. CrimeLink reads complaint text, pulls out these hidden "
        "clues automatically, connects linked complaints into a visual network map, and groups them into ranked fraud rings "
        "so investigators can see the whole gang at a glance.\"",
        italic=True, after=8
    )

    # 2. How It Works
    add_h1("2. How CrimeLink Works (5 Simple Steps)")
    add_bullet("Step 1: Realistic Test Complaints (Synthetic Data Generator) - ",
               "Real police complaints are private and contain citizen personal data, so colleges and researchers cannot download them. "
               "To test our system properly, we built a synthetic generator modeled on real Indian scam types reported by I4C (Digital Arrest, "
               "Fake Investment, UPI/KYC Phishing, Task Fraud, and Loan App Extortion). We deliberately planted 8 hidden fraud rings plus 34 unrelated scams (105 complaints total) so we can verify whether our tool finds the exact right rings.")
    add_bullet("Step 2: Pulling Out Clues (Entity Extraction) - ",
               "Victims type complaints in messy plain text (for example, some write '+91 98112 34567' and others write '98112-34567'). "
               "Our Python parser uses pattern matching (Regex) to pull out phone numbers, UPI IDs, bank account numbers, IFSC codes, and website links, and converts them into one clean standard format so variations still match. "
               "Important detail: We do NOT link complaints just because they share an IFSC code, because thousands of innocent people can share the same bank branch.")
    add_bullet("Step 3: Catching Reused Scam Stories (Script Matching) - ",
               "Sometimes fraudsters buy a brand new SIM card and a new UPI ID, but keep reading the exact same fake CBI or investment script. "
               "CrimeLink temporarily hides the numbers/IDs in the text and compares the remaining wording between complaints of the same scam type. If two stories match closely, it draws a dashed similarity link between them.")
    add_bullet("Step 4: Building the Connection Map & Finding Gangs (Bipartite Graph + Louvain) - ",
               "We draw a two-type graph (called a bipartite graph): blue boxes are Complaints, and colored shapes are Clues (Bank A/C, UPI ID, Phone, Website). "
               "Even if Complaint 1 shares a phone with Complaint 2, and Complaint 2 shares a bank account with Complaint 3, the graph connects 1, 2, and 3 together (a multi-hop link). "
               "Then we run the Louvain clustering algorithm, which automatically splits the big web into tight groups (Fraud Rings) while cutting apart weak accidental links.")
    add_bullet("Step 5: Explaining the Link Clearly - ",
               "Instead of just showing a mysterious score, CrimeLink lists simple sentences explaining why those cases are grouped together (for example: 'UPI quick.settle590@okhdfcbank links 5 complaints across 4 states').")

    # 3. Live Website Walkthrough
    add_h1("3. How to Demo the Live Website (https://kanishksigar.me/crimelink/)")
    add_p(
        "The web app is kept clean and focused with 4 summary cards at the top and 2 main tabs so you can walk through everything in 2 minutes during your presentation:"
    )
    add_bullet("Top 4 Summary Cards: ", "Shows 105 Total Complaints, 9 Detected Fraud Rings, 25 Shared Mule Entities (clues used more than once), and Rs. 4.25 Cr Total Reported Loss.")
    add_bullet("Tab 1 (Fraud Ring Explorer): ",
               "Left panel lists all detected rings ranked by severity/loss. You can search by phone/UPI/city or filter by scam type. "
               "Middle panel shows the interactive network map (click 'Show All Rings' to show the full overview of all rings, or click one ring to zoom into its clues). "
               "Right panel ('Why These Cases Are Linked') shows the exact shared clues and linked victim narratives.")
    add_bullet("Tab 2 (Test New Complaint): ",
               "Great for a live demo! Click 'Sample 1: Fake Investment (Shared UPI)' (or type your own text), then click 'Check & Link Complaint'. "
               "Right on screen, it pulls out the UPI handle, tells you it matched CL-RING-01, shows the 5 earlier complaints sharing that exact UPI, updates the total count to 106, and adds the new complaint node to the graph.")

    # 4. What Is Done in the Paper
    add_h1("4. What Is Covered in Your Research Paper (Phase-I Scope)")
    add_p(
        "Your Word document (CrimeLink_Research_Paper.docx) follows the IEEE two-column paper format with you, Devanshi, and Ms. Shraddha Kaparwan as authors. "
        "As required for Phase-I, it covers Part 1 and Part 2 clearly without heavy mathematical formulas:"
    )
    add_bullet("Abstract & Keywords: ", "Short summary of the cybercrime problem, why isolated lookups fail, and how CrimeLink uses entity extraction, text matching, and graph clustering.")
    add_bullet("Section I (Introduction): ", "Explains India's UPI fraud growth, why local police stations miss connected gangs, Fig. 1 (System Overview diagram), and 4 clear contributions.")
    add_bullet("Section II (Literature Review & Research Gap): ", "Reviews 23 research papers across 4 themes (Police NLP, Banking Graph Fraud, Community Detection, Synthetic Data & Explainability) plus Table I comparing existing studies with CrimeLink.")
    add_bullet("Section III (Proposed Methodology): ", "Explains our 5-layer system (Fig. 2), Table II (each module's job), how clues and scripts are matched, how the bipartite graph + Louvain grouping work (Fig. 3), and Table III (tools used).")
    add_bullet("Phase-II Plan (What Comes Next): ", "In Phase-II (next semester), you will add Section IV (full testing results and comparisons) and submit the completed paper to a Scopus-indexed conference or journal.")

    # 5. Slide-by-Slide Presentation Plan
    add_h1("5. Recommended 8-Slide Presentation Plan (Who Says What)")
    slides = [
        ("Slide", "Slide Topic", "What to Show & Say"),
        ("1", "Title & Team", "Project title, Team ID CSE27-408, Kanishk (2318940), Devanshi (2318724), Mentor: Ms. Shraddha Kaparwan."),
        ("2", "Problem & Motivation", "Kanishk: Explain how NCRP 1930 handles cases one by one while scammers reuse the same UPIs/accounts across states."),
        ("3", "Literature & Research Gap", "Devanshi: Bank fraud tools need private bank logs; police text tools only classify single reports. Nobody connects unstructured complaints into an explainable graph."),
        ("4", "System Architecture (Fig. 1 / Fig. 2)", "Kanishk: Walk through the 5 layers: Synthetic Data -> Clue Extraction -> Script Similarity -> Graph Clustering -> Web Dashboard."),
        ("5", "How Clues & Graph Work (Fig. 3)", "Kanishk: Show how Complaint 1 -> Phone -> Complaint 2 -> Bank A/C -> Complaint 3 forms a multi-hop ring, and why IFSC is excluded from merging."),
        ("6", "Live Web Demo (kanishksigar.me/crimelink/)", "Devanshi: Open the live website! Show 'All Rings' overview, click CL-RING-01, then go to 'Test New Complaint' and link Sample 1 live."),
        ("7", "Phase-I Status & Paper", "Devanshi: Confirm working Python + Cytoscape prototype, 3/3 passing tests, Phase-I Report, and Research Paper Parts 1 & 2 complete."),
        ("8", "Future Work (Phase-II)", "Both: Adding Hindi/Hinglish text support, persistent Neo4j database, and submitting full paper results to a conference."),
    ]
    t_s = doc.add_table(rows=len(slides), cols=3)
    t_s.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_s.autofit = False
    for ci, w in enumerate([Inches(0.6), Inches(1.8), Inches(4.0)]):
        t_s.columns[ci].width = w
    for ri, rdata in enumerate(slides):
        cells = t_s.rows[ri].cells
        for ci, txt in enumerate(rdata):
            if ri == 0:
                set_cell_bg(cells[ci], "E0EDC9")
            p = cells[ci].paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(txt)
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            r.font.bold = (ri == 0 or ci < 2)
            set_cell_margins(cells[ci], top=45, bottom=45, left=60, right=60)

    # 6. Top Viva Questions
    add_h1("6. Top Viva Questions & Simple Answers")
    qas = [
        ("Q1. Where did you get the cybercrime complaint data?",
         "Real police NCRP complaints contain private citizen details and cannot be shared publicly. So we built a synthetic generator modeled on real Indian scam types from I4C reports, and deliberately planted 8 hidden fraud rings inside 105 complaints to test whether our algorithm finds them accurately."),
        ("Q2. What is a 'bipartite graph' in simple words?",
         "It is just a network with two separate types of dots: Complaints on one side, and Clues (Phone, UPI, Bank A/C, Website) on the other side. Lines only go between a Complaint and the Clues mentioned inside it."),
        ("Q3. What does the Louvain algorithm do?",
         "Louvain automatically finds tight groups (communities) inside a big connected graph. It puts complaints that share strong financial clues into the same Fraud Ring, and avoids merging separate gangs that only touch weakly."),
        ("Q4. What if a scammer changes their phone number or UPI ID?",
         "First, multi-hop linking still catches them if they keep reusing the same bank account or website. Second, if they change every number and handle, our Script Matcher compares the cleaned complaint wording to link cases using the same deceptive story."),
        ("Q5. Why don't you link complaints using IFSC codes?",
         "An IFSC code represents a whole bank branch, not one person's account. Linking by IFSC would falsely merge hundreds of unrelated victims who simply paid different accounts at the same SBI or HDFC branch."),
        ("Q6. How does your website run without a paid backend server?",
         "Our Python engine processes the benchmark data and exports a clean JSON bundle hosted directly on my portfolio (kanishksigar.me/crimelink/). When a user tests a new complaint on the website, JavaScript runs the exact same regex extraction and matching rules right inside the browser in real time."),
        ("Q7. What are your individual roles in the project?",
         "Kanishk built the synthetic data generator, entity extraction/script similarity engine, and Louvain graph clustering backend. Devanshi handled the literature survey, explainability output design, website testing/demo workflow, and report/paper documentation."),
        ("Q8. What is remaining for Phase-II next semester?",
         "In Phase-II we will add support for Hindi/Hinglish narratives, connect persistent database storage (PostgreSQL/Neo4j), run larger scale benchmarks for Section IV of the research paper, and submit the paper to a Scopus-indexed venue."),
    ]
    for q, a in qas:
        add_p(q, bold=True, size=11, after=2)
        add_p("Answer: " + a, size=10.5, after=6)

    doc.save(str(OUT_DOCX))
    print(f"Saved: {OUT_DOCX}")


if __name__ == "__main__":
    build_viva_guide()
