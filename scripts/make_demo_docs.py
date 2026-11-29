"""Create 3 fictional demo documents (HTML → PNG) in demo_docs/. Deadlines are relative to today.

Run once; the PNGs are committed so their cache hash stays stable.
"""
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.render import render_html_files  # noqa: E402

OUT = ROOT / "demo_docs"
T = date.today()


def d(days: int) -> str:
    x = T + timedelta(days=days)
    return f"{x.day} {x.strftime('%B %Y')}"


CSS = """
body { width: 1240px; height: 1754px; margin: 0; padding: 90px 110px; box-sizing: border-box;
       font-family: Georgia, 'Times New Roman', serif; color: #1d1d1d; background: #fdfdfb; font-size: 25px;
       line-height: 1.55; position: relative; }
.head { display: flex; justify-content: space-between; align-items: center; border-bottom: 4px double #333;
        padding-bottom: 18px; margin-bottom: 30px; }
.org { font-size: 40px; font-weight: bold; letter-spacing: .5px; }
.sub { font-size: 19px; color: #555; }
.logo { width: 96px; height: 96px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
        color: #fff; font-size: 40px; font-weight: bold; }
.meta { display: flex; justify-content: space-between; font-size: 22px; margin-bottom: 26px; }
h2 { text-align: center; text-decoration: underline; font-size: 28px; margin: 18px 0 24px; }
p { margin: 0 0 18px; text-align: justify; }
ul, ol { margin: 0 0 18px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0 22px; font-size: 22px; }
td, th { border: 1px solid #555; padding: 10px 14px; text-align: left; }
th { background: #eee; }
.sign { margin-top: 50px; }
.foot { position: absolute; bottom: 50px; left: 110px; right: 110px; border-top: 1px solid #999;
        padding-top: 12px; font-size: 18px; color: #666; display: flex; justify-content: space-between; }
.sample { color: #b00; font-weight: bold; letter-spacing: 1px; }
"""

BANK = f"""
<div class="head"><div><div class="org">Sahyog Sahakari Bank Ltd.</div>
<div class="sub">Fictional Co-operative Bank · Branch: Rampur Main Road</div></div>
<div class="logo" style="background:#1f4e8c">SSB</div></div>
<div class="meta"><div>Ref: SSB/KYC/2026/4471</div><div>Date: {d(0)}</div></div>
<p>To,<br>Shri Ramesh Kumar Verma<br>House No. 12, Gandhi Nagar, Rampur</p>
<p><b>Account No.: 501002345678912</b></p>
<h2>Subject: Periodic Updation of KYC — Final Reminder</h2>
<p>Dear Customer,</p>
<p>As per regulatory guidelines, the KYC (Know Your Customer) details of your savings account are due for periodic updation.</p>
<p>Please update your KYC by {d(14)}.</p>
<p>Please visit your home branch with self-attested copies of the following documents:</p>
<ol><li>Aadhaar card</li><li>PAN card</li><li>One recent passport-size photograph</li></ol>
<p>KYC updation is free of charge. The bank never asks for OTP or PIN over phone.</p>
<p>If the KYC is not updated by the due date, transactions in your account will be restricted until updation is completed.</p>
<p>For any query, please contact the branch between 10:00 AM and 4:00 PM on working days.</p>
<div class="sign">Yours faithfully,<br><br><b>Branch Manager</b><br>Sahyog Sahakari Bank Ltd., Rampur</div>
<div class="foot"><span>This is a computer-generated letter.</span><span class="sample">SAMPLE — FOR DEMO · FICTIONAL</span></div>
"""

SCHOOL = f"""
<div class="head"><div><div class="org">Nav Prabhat Public School</div>
<div class="sub">Fictional School · Sector 9, Shantipur · CBSE Pattern</div></div>
<div class="logo" style="background:#2e7d32">NPS</div></div>
<div class="meta"><div>Circular No. NPPS/2026-27/38</div><div>Date: {d(0)}</div></div>
<h2>Circular: Third Quarter Fee and Parent-Teacher Meeting</h2>
<p>Dear Parents,</p>
<p>This is to inform you that the fee for the third quarter (January–March) is now due.</p>
<table><tr><th>Class</th><th>Quarterly Fee</th></tr>
<tr><td>Class 1 to 5</td><td>Rs. 8500</td></tr><tr><td>Class 6 to 8</td><td>Rs. 9750</td></tr></table>
<p>The last date to deposit the fee is {d(10)}.</p>
<p>A late fine of Rs. 50 per day will be charged after the last date.</p>
<p>Fee can be paid at the school office or through the school app.</p>
<p>The Parent-Teacher Meeting (PTM) will be held on {d(12)} from 9:00 AM to 12:00 noon.</p>
<p>Parents are requested to bring the following on the PTM day:</p>
<ul><li>Student's school diary</li><li>Fee receipt of the second quarter</li><li>Signed copy of the half-yearly report card</li></ul>
<p>Attendance of at least one parent at the PTM is compulsory.</p>
<div class="sign">Regards,<br><br><b>Principal</b><br>Nav Prabhat Public School</div>
<div class="foot"><span>Shantipur · Fictional institution</span><span class="sample">SAMPLE — FOR DEMO · FICTIONAL</span></div>
"""

INSURANCE = f"""
<div class="head"><div><div class="org">Suraksha Kavach General Insurance</div>
<div class="sub">Fictional Insurer · Health Policy Schedule — Page 2 of 6</div></div>
<div class="logo" style="background:#8e2430">SK</div></div>
<div class="meta"><div>Policy: Parivar Swasthya Plus (Family Floater)</div><div>Issued: {d(0)}</div></div>
<h2>Important Terms and Conditions</h2>
<table><tr><th>Item</th><th>Details</th></tr>
<tr><td>Sum Insured</td><td>Rs. 300000 per family per year</td></tr>
<tr><td>Co-payment</td><td>20% of every admissible claim</td></tr>
<tr><td>Initial waiting period</td><td>30 days from policy start (except accidents)</td></tr>
<tr><td>Room rent limit</td><td>1% of Sum Insured per day</td></tr></table>
<p><b>1. Co-payment:</b> The insured person shall bear 20% of each admissible claim amount. The company will pay the remaining 80%.</p>
<p><b>2. Waiting period:</b> Any illness in the first 30 days from the policy start date is not covered, except accidental injuries.</p>
<p><b>3. Claim intimation:</b> The claim must be filed within 7 days of discharge from the hospital, along with original bills and the discharge summary.</p>
<p><b>4. Late claims:</b> Claims filed after 7 days of discharge may be rejected.</p>
<p><b>5. Cashless facility:</b> Cashless treatment is available only at network hospitals listed on the company website.</p>
<p>Please read the full policy wording carefully. Keep this page with your policy documents.</p>
<div class="foot"><span>Suraksha Kavach is a fictional company</span><span class="sample">SAMPLE — FOR DEMO · FICTIONAL</span></div>
"""


def main():
    OUT.mkdir(exist_ok=True)
    docs = {"bank_kyc_letter": BANK, "school_circular": SCHOOL, "insurance_policy": INSURANCE}
    htmls, pngs = [], []
    for name, body in docs.items():
        h = OUT / f"{name}.html"
        h.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head>"
                     f"<body>{body}</body></html>", encoding="utf-8")
        htmls.append(h)
        pngs.append(OUT / f"{name}.png")
    render_html_files(htmls, pngs, width=1240, height=1754)
    for h in htmls:
        h.unlink()
    print("wrote", *[p.name for p in pngs])


if __name__ == "__main__":
    main()
