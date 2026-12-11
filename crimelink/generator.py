"""Synthetic NCRP-style cybercrime complaint generator with planted fraud rings."""

from __future__ import annotations

import random
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple


CITIES_STATES = [
    ("Dehradun", "Uttarakhand"),
    ("Bengaluru", "Karnataka"),
    ("Pune", "Maharashtra"),
    ("Jaipur", "Rajasthan"),
    ("Noida", "Uttar Pradesh"),
    ("Hyderabad", "Telangana"),
    ("Lucknow", "Uttar Pradesh"),
    ("Chandigarh", "Punjab"),
    ("Ahmedabad", "Gujarat"),
    ("Kochi", "Kerala"),
    ("Gurugram", "Haryana"),
    ("Bhopal", "Madhya Pradesh"),
]

BANK_CODES = ["HDFC", "ICIC", "SBIN", "UTIB", "KKBK", "PUNB", "BARB", "IDFB"]
UPI_HANDLES = ["okaxis", "okhdfcbank", "okicici", "oksbi", "ybl", "ibl", "axl", "paytm"]

VICTIM_FIRST_NAMES = [
    "Aarav", "Priya", "Rohan", "Neha", "Vikram", "Ananya", "Siddharth", "Kavita",
    "Manish", "Pooja", "Rahul", "Sneha", "Arjun", "Divya", "Karan", "Meera",
    "Nikhil", "Shreya", "Gaurav", "Aditi", "Deepak", "Nandini", "Vivek", "Swati",
]

TYPOLOGY_CONFIGS: Dict[str, Dict[str, Any]] = {
    "Digital Arrest": {
        "amount_range": (45000, 1250000),
        "ring_signatures": [
            "DHL Mumbai Andheri hub seized passport parcel containing MDMA narcotics; directed to Skype Room #402 for RBI asset verification",
            "TRAI Delhi telecom tower illegal SIM issuance notice; forced to stay on continuous Zoom surveillance for Supreme Court clearance",
        ],
        "templates": [
            (
                "Received a WhatsApp video call from {phone} impersonating a {agency} officer claiming {signature}. "
                "They threatened immediate digital arrest unless I verified my funds via escrow transfer of Rs. {amount:,} "
                "to account {account} (IFSC {ifsc}) or UPI {upi}. Fake warrant link sent via {domain}."
            ),
            (
                "Caller from {phone} posed as {agency} cyber cell inspector citing {signature}. "
                "Kept me under continuous video coercion and instructed me to remit INR {amount:,} "
                "to beneficiary A/C {account} with IFSC {ifsc}. Secondary transfer went to {upi}."
            ),
            (
                "Threatened with arrest warrant from {agency} over {signature}. Caller using {phone} "
                "demanded deposit of Rs. {amount:,} for clearance via {upi} and portal {domain}."
            ),
        ],
        "agencies": ["CBI", "Mumbai Crime Branch", "Narcotics Bureau", "ED Enforcement"],
        "domains": ["cbi-efile-verify.in", "trai-noc-clearance.co.in", "fedex-customs-desk.in", "mha-cyber-notice.org"],
    },
    "Fake Investment": {
        "amount_range": (25000, 1450000),
        "ring_signatures": [
            "Quantum Alpha Institutional Block Desk promising 300% upper-circuit allotment on BSE SME IPO shares",
            "Goldman Institutional VIP HNI Syndicate offering OTC institutional arbitrage with locked withdrawal tax fee",
        ],
        "templates": [
            (
                "Added to a Telegram group by {phone} promoting {signature}. "
                "Downloaded their trading APK from {domain} and transferred Rs. {amount:,} to A/C {account} "
                "(IFSC {ifsc}) and UPI handle {upi}. Withdrawal was blocked demanding capital gains fee."
            ),
            (
                "Contacted on WhatsApp via {phone} regarding {signature}. "
                "App dashboard on {domain} displayed fabricated returns so I invested INR {amount:,} via {upi} "
                "and bank account {account} IFSC {ifsc} before being removed from the channel."
            ),
            (
                "Lured into {signature} hosted at {domain}. Group admin at {phone} "
                "collected Rs. {amount:,} into mule VPA {upi} before disabling login access."
            ),
        ],
        "agencies": ["SEBI Desk", "NSE Institutional"],
        "domains": ["sebi-vip-trade.in", "zerodha-block-pro.co.in", "bullrun-ipo-desk.com", "alpha-quant-invest.in"],
    },
    "UPI / KYC Phishing": {
        "amount_range": (8000, 280000),
        "ring_signatures": [
            "PAN card Re-KYC suspension tonight requiring AnyDesk screen share and debit card CVV confirmation",
            "State electricity meter disconnection alert within 2 hours requiring Rs. 10 quick-pay verification",
        ],
        "templates": [
            (
                "Got an urgent SMS citing {signature} via {domain}. "
                "Caller from {phone} instructed me to approve a Rs. {amount:,} collect request to {upi}, "
                "draining funds into account {account} (IFSC {ifsc})."
            ),
            (
                "Received alert about {signature} from {phone}. Clicked {domain} and entered "
                "UPI PIN for verification, resulting in unauthorized debit of INR {amount:,} to {upi} and A/C {account}."
            ),
            (
                "Fraudster calling from {phone} cited {signature}. "
                "Directed me to {domain} and tricked me into transferring Rs. {amount:,} to VPA {upi} (IFSC {ifsc})."
            ),
        ],
        "agencies": ["KYC Desk"],
        "domains": ["hdfc-kyc-renew.in", "powerbill-quickpay.co.in", "sbi-yono-verify.xyz", "axis-reward-claim.in"],
    },
    "Task / Job Fraud": {
        "amount_range": (12000, 420000),
        "ring_signatures": [
            "Luxury boutique hotel Google Maps 5-star review tasks followed by mandatory VIP merchant prepaid orders",
            "YouTube creator subscription boosting coupled with prepaid USDT crypto tier lock-ins",
        ],
        "templates": [
            (
                "Offered part-time income involving {signature} via Telegram from {phone}. Initial small "
                "payouts built trust, after which prepaid merchant tiers required depositing Rs. {amount:,} to {upi} "
                "and account {account} (IFSC {ifsc}) on {domain}."
            ),
            (
                "Recruited through WhatsApp {phone} for {signature} on {domain}. "
                "Paid INR {amount:,} in escalating VIP levels to UPI ID {upi} and A/C {account} (IFSC {ifsc}). "
                "Withdrawal froze citing credit score penalty."
            ),
            (
                "Task scam centered on {signature} operated via {domain} and helpline {phone}. Lost Rs. {amount:,} "
                "across multiple UPI transfers to {upi}."
            ),
        ],
        "agencies": ["HR Recruiter"],
        "domains": ["amazon-merchant-task.in", "booking-review-vip.co.in", "flipkart-boost-jobs.com", "tripadvisor-task-pro.in"],
    },
    "Loan App Extortion": {
        "amount_range": (5000, 140000),
        "ring_signatures": [
            "7-day zero-CIBIL instant credit APK harvesting phone gallery and threatening WhatsApp contact broadcast",
        ],
        "templates": [
            (
                "Installed lending APK from {domain} using {signature}. Even after repaying principal, "
                "recovery agents from {phone} sent morphed images and extorted Rs. {amount:,} into UPI {upi} and "
                "bank account {account} (IFSC {ifsc})."
            ),
            (
                "Unauthorized micro-loan auto-credited after visiting {domain} ({signature}). Harassment calls "
                "from {phone} forced repayment of INR {amount:,} to VPA {upi}."
            ),
        ],
        "agencies": ["Recovery Desk"],
        "domains": ["cashinstant-loan.in", "rupeekwik-credit.co.in", "fastpaisa-app.xyz", "easyloan-pro.in"],
    },
}

SINGLETON_SCENARIOS = [
    "purchased a used camera on classifieds and wired Rs. {amount:,} via UPI {upi} to seller {phone} who vanished",
    "clicked a counterfeit flight rescheduling helpline {phone} and paid INR {amount:,} on {domain} to A/C {account} ({ifsc})",
    "responded to an army-cantonment bike sale ad from {phone}; transferred Rs. {amount:,} token money to {upi}",
    "encountered a matrimonial gift customs fee scam from {phone}; remitted INR {amount:,} to account {account} IFSC {ifsc}",
    "booked a pilgrimage homestay on {domain} and sent Rs. {amount:,} advance to VPA {upi} and number {phone}",
    "received fake municipal water-tax rebate link {domain}; lost INR {amount:,} to beneficiary {account} ({ifsc})",
    "trusted an impersonated gas-pipeline technician {phone} and approved Rs. {amount:,} mandate to {upi}",
    "registered on bogus government laptop-distribution site {domain} paying Rs. {amount:,} fee via {upi} and {phone}",
    "hired fake packers-and-movers via {phone}; paid INR {amount:,} transit insurance to A/C {account} IFSC {ifsc}",
    "bought discounted concert passes on {domain}; transferred Rs. {amount:,} to {upi} and received invalid QR code",
    "victimized by fake pet-adoption transport fee requested from {phone} into bank account {account} ({ifsc})",
    "tricked into paying INR {amount:,} security deposit for work-from-home data-entry kit via {upi} ({domain})",
]


@dataclass
class ComplaintRecord:
    complaint_id: str
    filed_at: str
    city: str
    state: str
    typology: str
    amount_inr: int
    narrative: str
    structured_phone: str | None
    structured_upi: str | None
    ground_truth_ring: str


def _random_phone(rng: random.Random) -> str:
    prefix = rng.choice(["98", "97", "99", "96", "88", "87", "70", "78", "93", "91"])
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+91{prefix}{rest}"


def _format_phone_variant(canonical_phone: str, rng: random.Random) -> str:
    digits = canonical_phone.replace("+91", "")
    style = rng.choice(["plus91_space", "plus91_dash", "bare", "grouped"])
    if style == "plus91_space":
        return f"+91 {digits}"
    if style == "plus91_dash":
        return f"+91-{digits[:5]}-{digits[5:]}"
    if style == "grouped":
        return f"{digits[:5]} {digits[5:]}"
    return digits


def _random_ifsc(rng: random.Random) -> str:
    bank = rng.choice(BANK_CODES)
    branch = f"{rng.randint(100, 999999):06d}"
    return f"{bank}0{branch}"


def _random_account(rng: random.Random) -> str:
    length = rng.choice([11, 12, 14, 16])
    first = str(rng.randint(1, 9))
    rest = "".join(str(rng.randint(0, 9)) for _ in range(length - 1))
    return first + rest


def _random_upi(rng: random.Random, seed_word: str | None = None) -> str:
    stems = [
        "verify.desk", "pay.support", "escrow.rbi", "trade.vip", "helpdesk.pay",
        "kiran.ent", "arjun.traders", "global.clear", "fast.remit", "merchant.hub",
        "cyber.verify", "smart.fin", "apex.capital", "seva.pay", "quick.settle",
    ]
    stem = seed_word or rng.choice(stems)
    suffix = str(rng.randint(10, 999))
    handle = rng.choice(UPI_HANDLES)
    return f"{stem}{suffix}@{handle}"


def generate_dataset(
    num_rings: int = 8,
    complaints_per_ring: Tuple[int, int] = (7, 10),
    noise_complaints: int = 34,
    seed: int = 42,
) -> List[Dict[str, Any]]:
    """Generate realistic NCRP-like cybercrime complaints with planted ground-truth rings."""
    rng = random.Random(seed)
    records: List[ComplaintRecord] = []
    typology_names = list(TYPOLOGY_CONFIGS.keys())
    base_time = datetime(2026, 11, 1, 9, 0, 0)
    idx_counter = 1

    # Shared third-party payment-gateway/aggregator domain occasionally abused across two rings
    # (tests Louvain's ability to keep dense communities separated despite a weak noisy bridge)
    shared_noisy_domain = "quick-escrow-gateway.in"

    for r_idx in range(1, num_rings + 1):
        ring_id = f"RING-{r_idx:02d}"
        typology = typology_names[(r_idx - 1) % len(typology_names)]
        cfg = TYPOLOGY_CONFIGS[typology]

        ring_phones = [_random_phone(rng) for _ in range(rng.randint(2, 3))]
        ring_upis = [_random_upi(rng) for _ in range(rng.randint(2, 3))]
        ring_accounts = [(_random_account(rng), _random_ifsc(rng)) for _ in range(rng.randint(1, 2))]
        ring_domain = rng.choice(cfg["domains"])
        ring_agency = cfg["agencies"][0]
        sig_idx = (r_idx - 1) // len(typology_names)
        ring_sig = cfg["ring_signatures"][sig_idx % len(cfg["ring_signatures"])]

        ring_size = rng.randint(*complaints_per_ring)
        templates = cfg["templates"]

        for k in range(ring_size):
            p_pick = ring_phones[k % len(ring_phones)]
            u_pick = ring_upis[(k // 2) % len(ring_upis)]
            a_pick, ifsc_pick = ring_accounts[(k // 3) % len(ring_accounts)]
            dom_pick = ring_domain

            # One complaint in Ring 1 and Ring 2 accidentally passes through the shared gateway domain
            if r_idx in (1, 2) and k == 2:
                dom_pick = shared_noisy_domain

            # Last complaint in each ring rotates all identifiers to test script-similarity recovery
            if k == ring_size - 1:
                p_pick = _random_phone(rng)
                u_pick = _random_upi(rng, seed_word="fresh.mule")
                a_pick, ifsc_pick = _random_account(rng), _random_ifsc(rng)
                dom_pick = f"mirror-portal-{r_idx}-{k}.in"
                tpl = templates[0]
            else:
                tpl = templates[k % len(templates)]

            city, state = rng.choice(CITIES_STATES)
            amt_min, amt_max = cfg["amount_range"]
            amount = rng.randrange(amt_min, amt_max, 500)

            narrative = tpl.format(
                phone=_format_phone_variant(p_pick, rng),
                upi=u_pick,
                account=a_pick,
                ifsc=ifsc_pick,
                domain=dom_pick,
                amount=amount,
                agency=ring_agency,
                signature=ring_sig,
            )

            structured_phone = p_pick if rng.random() > 0.45 else None
            structured_upi = u_pick if rng.random() > 0.55 else None

            filed_dt = base_time + timedelta(hours=rng.randint(1, 720))
            records.append(
                ComplaintRecord(
                    complaint_id=f"NCRP-2026-{idx_counter:04d}",
                    filed_at=filed_dt.strftime("%Y-%m-%d %H:%M"),
                    city=city,
                    state=state,
                    typology=typology,
                    amount_inr=amount,
                    narrative=narrative,
                    structured_phone=structured_phone,
                    structured_upi=structured_upi,
                    ground_truth_ring=ring_id,
                )
            )
            idx_counter += 1

    # Isolated singleton complaints with diverse scenarios
    for s_idx in range(1, noise_complaints + 1):
        typology = rng.choice(typology_names)
        cfg = TYPOLOGY_CONFIGS[typology]
        city, state = rng.choice(CITIES_STATES)
        amt_min, amt_max = cfg["amount_range"]
        amount = rng.randrange(amt_min, amt_max, 500)

        p_pick = _random_phone(rng)
        u_pick = _random_upi(rng, seed_word="solo.pay")
        a_pick = _random_account(rng)
        ifsc_pick = _random_ifsc(rng)
        domain = f"isolated-portal-{s_idx}.in"
        victim = rng.choice(VICTIM_FIRST_NAMES)

        scenario = SINGLETON_SCENARIOS[(s_idx - 1) % len(SINGLETON_SCENARIOS)].format(
            phone=_format_phone_variant(p_pick, rng),
            upi=u_pick,
            account=a_pick,
            ifsc=ifsc_pick,
            domain=domain,
            amount=amount,
        )
        narrative = f"Victim {victim} from {city} ({state}) {scenario}. Police station diary ref SD-{1000 + s_idx * 17}."

        filed_dt = base_time + timedelta(hours=rng.randint(1, 720))
        records.append(
            ComplaintRecord(
                complaint_id=f"NCRP-2026-{idx_counter:04d}",
                filed_at=filed_dt.strftime("%Y-%m-%d %H:%M"),
                city=city,
                state=state,
                typology=typology,
                amount_inr=amount,
                narrative=narrative,
                structured_phone=p_pick if rng.random() > 0.35 else None,
                structured_upi=u_pick if rng.random() > 0.45 else None,
                ground_truth_ring=f"SINGLETON-{s_idx:04d}",
            )
        )
        idx_counter += 1

    rng.shuffle(records)
    return [asdict(r) for r in records]
