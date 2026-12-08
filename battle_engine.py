"""AI Decision Battle - Multi-Agent Decision Support Platform Engine.

Provides multi-perspective evaluation, agent debate & rebuttals,
multi-criteria scoring (MCDA), and Grand Arbiter meta-synthesis.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class CriteriaWeight:
    name: str
    weight: float  # 0.0 to 1.0 (normalized)
    description: str = ""
    higher_is_better: bool = True


@dataclass
class OptionSpec:
    id: str
    name: str
    price: str
    tagline: str
    key_features: list[str]
    raw_specs: dict[str, str] = field(default_factory=dict)
    # Dimension ratings (1 to 100)
    cost_score: float = 70.0
    performance_score: float = 70.0
    reliability_score: float = 70.0
    practical_score: float = 70.0
    risk_score: float = 70.0  # higher means safer/lower risk
    pros: list[str] = field(default_factory=list)
    cons: list[str] = field(default_factory=list)


@dataclass
class AgentPersona:
    id: str
    name: str
    title: str
    avatar: str
    theme_color: str
    motto: str
    philosophy: str
    primary_criteria: str
    bias_weights: dict[str, float]


@dataclass
class AgentPitch:
    agent_id: str
    agent_name: str
    agent_avatar: str
    theme_color: str
    favorite_option_id: str
    favorite_option_name: str
    stance_headline: str
    argument: str
    highlighted_metrics: list[str]
    rankings: list[dict[str, Any]]


@dataclass
class RebuttalPoint:
    challenger_agent_id: str
    challenger_name: str
    target_agent_id: str
    target_name: str
    target_option_name: str
    clash_topic: str
    critique: str
    verdict: str


@dataclass
class GrandArbiterVerdict:
    winner_option_id: str
    winner_option_name: str
    winner_score: float
    confidence_level: str
    verdict_summary: str
    key_reasons: list[str]
    best_alternative_id: str
    best_alternative_name: str
    alternative_condition: str
    trade_off_analysis: list[dict[str, str]]
    who_should_pick_what: list[dict[str, str]]


@dataclass
class BattleResult:
    scenario_title: str
    scenario_description: str
    budget: str
    options: list[dict[str, Any]]
    criteria: list[dict[str, Any]]
    agent_pitches: list[dict[str, Any]]
    clash_rebuttals: list[dict[str, Any]]
    composite_scores: list[dict[str, Any]]
    arbiter_verdict: dict[str, Any]


# ==============================================================================
# AGENT PERSONAS DEFINITION
# ==============================================================================

AGENTS: list[AgentPersona] = [
    AgentPersona(
        id="pennywise",
        name="PennyWise AI",
        title="The Budget & Value Hawk",
        avatar="🦅",
        theme_color="#10b981",  # Emerald Green
        motto="Never overpay for unused overhead. Maximum value per rupee.",
        philosophy=(
            "Focuses ruthlessly on upfront cost, total cost of ownership (TCO), "
            "price-to-performance efficiency, and preventing buyer's remorse."
        ),
        primary_criteria="cost",
        bias_weights={
            "cost": 0.50,
            "performance": 0.15,
            "reliability": 0.15,
            "practical": 0.10,
            "risk": 0.10,
        },
    ),
    AgentPersona(
        id="turbomax",
        name="TurboMax AI",
        title="The Performance & Power Beast",
        avatar="⚡",
        theme_color="#f59e0b",  # Amber Gold
        motto="Raw benchmark muscle and future-proof headroom win every time.",
        philosophy=(
            "Prioritizes processing power, GPU compute, high-bandwidth memory, "
            "and multi-tasking headroom so you never face bottlenecks."
        ),
        primary_criteria="performance",
        bias_weights={
            "cost": 0.10,
            "performance": 0.50,
            "reliability": 0.15,
            "practical": 0.15,
            "risk": 0.10,
        },
    ),
    AgentPersona(
        id="aegis",
        name="Aegis AI",
        title="The Reliability & Risk Sentinel",
        avatar="🛡️",
        theme_color="#ef4444",  # Shield Red
        motto="A fast machine that breaks down or overheats is a liability.",
        philosophy=(
            "Evaluates structural build quality, thermal architecture, component failure rates, "
            "warranty coverage, and long-term durability under stress."
        ),
        primary_criteria="reliability",
        bias_weights={
            "cost": 0.10,
            "performance": 0.15,
            "reliability": 0.45,
            "practical": 0.10,
            "risk": 0.20,
        },
    ),
    AgentPersona(
        id="harmony",
        name="Harmony AI",
        title="The User Experience & Pragmatist",
        avatar="🎯",
        theme_color="#8b5cf6",  # Violet
        motto="Daily comfort, battery endurance, and real-world ergonomics trump specs.",
        philosophy=(
            "Champions real-world daily utility: screen color accuracy, battery runtime, "
            "keyboard travel, portability, acoustics, and seamless user satisfaction."
        ),
        primary_criteria="practical",
        bias_weights={
            "cost": 0.15,
            "performance": 0.15,
            "reliability": 0.15,
            "practical": 0.45,
            "risk": 0.10,
        },
    ),
    AgentPersona(
        id="omnijudge",
        name="OmniJudge AI",
        title="The Grand Arbiter & Synthesizer",
        avatar="⚖️",
        theme_color="#3b82f6",  # Royal Blue
        motto="Impartial synthesis through multi-criteria decision analysis.",
        philosophy=(
            "Synthesizes conflicting agent perspectives, calculates mathematically weighted "
            "decision matrices, balances trade-offs, and outputs decisive guidance."
        ),
        primary_criteria="balanced",
        bias_weights={
            "cost": 0.25,
            "performance": 0.25,
            "reliability": 0.20,
            "practical": 0.20,
            "risk": 0.10,
        },
    ),
]


# ==============================================================================
# CURATED PRESETS (Including Problem Statement Laptop Example)
# ==============================================================================

PRESETS: list[dict[str, Any]] = [
    {
        "id": "laptop-55k",
        "title": "Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment",
        "short_title": "Laptop Under ₹55k",
        "category": "Tech & Gadgets",
        "icon": "💻",
        "budget": "₹55,000",
        "description": (
            "A software engineering student / developer needs a reliable machine under ₹55,000 "
            "for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, "
            "and a vibrant display for entertainment and media streaming."
        ),
        "user_weights": {
            "cost": 0.25,
            "performance": 0.30,
            "reliability": 0.15,
            "practical": 0.25,
            "risk": 0.05,
        },
        "options": [
            {
                "id": "acer-swift-go",
                "name": "Acer Swift Go 14 OLED",
                "price": "₹54,990",
                "tagline": "Stunning 2.8K 90Hz OLED display with punchy Intel Core i5-13500H",
                "key_features": [
                    "Intel Core i5-13500H (12 Cores, 16 Threads, up to 4.7GHz)",
                    "14-inch 2.8K OLED (2880x1800), 90Hz, 100% DCI-P3, 500 nits",
                    "16 GB LPDDR5 4800MHz RAM | 512 GB PCIe Gen4 SSD",
                    "65Wh Battery (8-9 hours real-world runtime) with 65W Type-C charging",
                    "Lightweight all-metal chassis at 1.25 kg with backlit keyboard",
                ],
                "raw_specs": {
                    "CPU": "Intel Core i5-13500H (45W TDP)",
                    "RAM": "16 GB LPDDR5 (Soldered)",
                    "Storage": "512 GB Gen4 NVMe SSD (Expandable)",
                    "Display": "14\" 2.8K OLED 90Hz 100% DCI-P3",
                    "Battery": "65 Wh (Up to 9 hrs)",
                    "Weight": "1.25 kg",
                },
                "cost_score": 82.0,
                "performance_score": 89.0,
                "reliability_score": 79.0,
                "practical_score": 93.0,
                "risk_score": 80.0,
                "pros": [
                    "Top-tier 2.8K OLED display makes coding and video streaming sublime",
                    "H-series 12-core processor delivers rapid compilation times",
                    "Solid 65Wh battery and ultra-portable 1.25kg all-metal build",
                ],
                "cons": [
                    "Pushes the upper ₹55,000 budget limit",
                    "Soldered RAM prevents future memory expansion beyond 16GB",
                ],
            },
            {
                "id": "lenovo-thinkbook-15",
                "name": "Lenovo ThinkBook 15 Gen 5",
                "price": "₹48,990",
                "tagline": "Mil-Spec rock-solid enterprise durability with upgradeable RAM",
                "key_features": [
                    "AMD Ryzen 5 7530U (6 Cores, 12 Threads, 15W power-efficient)",
                    "15.6-inch Full HD IPS Anti-Glare (300 nits, TUV Low Blue Light)",
                    "16 GB DDR4 3200MHz RAM (Dual-channel, upgradeable to 40GB)",
                    "512 GB NVMe SSD with dual SSD slots",
                    "MIL-STD-810H military certified build, legendary spill-resistant keyboard",
                    "45Wh Battery with 65W RapidCharge (50% in 30 mins)",
                ],
                "raw_specs": {
                    "CPU": "AMD Ryzen 5 7530U (15W TDP)",
                    "RAM": "16 GB DDR4 (Upgradable to 40GB)",
                    "Storage": "512 GB SSD (Dual M.2 slots)",
                    "Display": "15.6\" FHD IPS Anti-Glare 300 nits",
                    "Battery": "45 Wh (Around 6.5 hrs)",
                    "Weight": "1.7 kg",
                },
                "cost_score": 91.0,
                "performance_score": 76.0,
                "reliability_score": 94.0,
                "practical_score": 78.0,
                "risk_score": 92.0,
                "pros": [
                    "Saves ₹6,000 under budget with exceptional reliability",
                    "Superb tactile keyboard and military-grade drop/spill resistance",
                    "Fully upgradeable RAM and dual storage slots give 5+ years longevity",
                ],
                "cons": [
                    "Standard 45% NTSC IPS screen looks washed out next to OLED",
                    "Slightly heavier at 1.7 kg for frequent campus backpack carry",
                ],
            },
            {
                "id": "asus-vivobook-16x",
                "name": "ASUS Vivobook 16X (Dedicated GPU)",
                "price": "₹53,990",
                "tagline": "Dedicated RTX 2050 4GB GPU for video editing and light gaming",
                "key_features": [
                    "AMD Ryzen 5 5600H (6 Cores, 12 Threads, 45W TDP)",
                    "NVIDIA GeForce RTX 2050 4GB GDDR6 Dedicated GPU",
                    "16-inch 16:10 WUXGA (1920x1200) Anti-Glare IPS display",
                    "16 GB DDR4 RAM | 512 GB PCIe 3.0 SSD",
                    "IceBlade dual heat pipes for sustained cooling",
                    "50Wh battery with 120W barrel charger",
                ],
                "raw_specs": {
                    "CPU": "AMD Ryzen 5 5600H (45W TDP)",
                    "GPU": "NVIDIA RTX 2050 4GB Dedicated",
                    "RAM": "16 GB DDR4 (1 slot upgradeable)",
                    "Storage": "512 GB PCIe 3.0 SSD",
                    "Display": "16\" 16:10 WUXGA IPS 300 nits",
                    "Battery": "50 Wh (Around 4.5 hrs)",
                    "Weight": "1.8 kg",
                },
                "cost_score": 83.0,
                "performance_score": 88.0,
                "reliability_score": 77.0,
                "practical_score": 71.0,
                "risk_score": 75.0,
                "pros": [
                    "Dedicated RTX 2050 GPU enables CUDA machine learning and gaming",
                    "Large 16:10 16-inch screen offers more vertical code lines",
                    "Strong multi-core cooling under sustained compiles",
                ],
                "cons": [
                    "Weakest battery life (4 to 4.5 hours due to dedicated GPU and older CPU)",
                    "Bulkier 120W power brick is inconvenient to carry to lectures",
                ],
            },
            {
                "id": "hp-15s-ryzen5",
                "name": "HP 15s-eq2182AU",
                "price": "₹44,990",
                "tagline": "Aggressive budget champion saving ₹10,000 on upfront cash",
                "key_features": [
                    "AMD Ryzen 5 5500U (6 Cores, 12 Threads)",
                    "16 GB DDR4 RAM | 512 GB SSD",
                    "15.6-inch FHD Micro-edge display (250 nits)",
                    "41Wh Battery with Fast Charge (45W charger)",
                    "1.69 kg plastic chassis with full numpad",
                ],
                "raw_specs": {
                    "CPU": "AMD Ryzen 5 5500U (15W TDP)",
                    "RAM": "16 GB DDR4",
                    "Storage": "512 GB SSD",
                    "Display": "15.6\" FHD 250 nits",
                    "Battery": "41 Wh (Around 5.5 hrs)",
                    "Weight": "1.69 kg",
                },
                "cost_score": 96.0,
                "performance_score": 70.0,
                "reliability_score": 72.0,
                "practical_score": 72.0,
                "risk_score": 74.0,
                "pros": [
                    "Massive ₹10,000 savings below budget ceiling",
                    "Sufficient for standard web dev, Python scripts, and college tasks",
                    "Widespread HP service center presence across tier 2/3 cities",
                ],
                "cons": [
                    "Noticeable chassis flex, plastic build, and fragile hinges",
                    "Dim 250 nits screen with washed out color contrast",
                    "Older Zen 2 architecture will feel sluggish sooner",
                ],
            },
        ],
    },
    {
        "id": "phone-30k",
        "title": "Smartphone Under ₹30,000: Camera vs Gaming vs Longevity",
        "short_title": "Phone Under ₹30k",
        "category": "Tech & Gadgets",
        "icon": "📱",
        "budget": "₹30,000",
        "description": (
            "Comparing top smartphones under ₹30,000 for a power user who wants clean software, "
            "great battery endurance, capable cameras for travel, and lag-free gaming."
        ),
        "user_weights": {
            "cost": 0.20,
            "performance": 0.30,
            "reliability": 0.20,
            "practical": 0.25,
            "risk": 0.05,
        },
        "options": [
            {
                "id": "oneplus-nord-4",
                "name": "OnePlus Nord 4 (128GB)",
                "price": "₹28,999",
                "tagline": "Sleek all-metal unibody with Snapdragon 7+ Gen 3 and 4 Android upgrades",
                "key_features": [
                    "Snapdragon 7+ Gen 3 (Flagship 4nm processor)",
                    "Unique CNC-machined metal unibody design",
                    "5,500 mAh battery with 100W SUPERVOOC charging",
                    "4 years OS updates + 6 years security patches",
                ],
                "raw_specs": {
                    "SoC": "Snapdragon 7+ Gen 3",
                    "Battery": "5,500 mAh / 100W",
                    "Build": "All-metal unibody",
                    "Updates": "4 OS / 6 Security",
                },
                "cost_score": 85.0,
                "performance_score": 92.0,
                "reliability_score": 90.0,
                "practical_score": 88.0,
                "risk_score": 89.0,
                "pros": ["Exceptional battery and premium metal build", "Longest software update promise in category"],
                "cons": ["Camera is decent but not class-leading in low light"],
            },
            {
                "id": "nothing-phone-2a-plus",
                "name": "Nothing Phone (2a) Plus",
                "price": "₹27,999",
                "tagline": "Clean bloat-free Nothing OS with iconic Glyph interface",
                "key_features": [
                    "MediaTek Dimensity 7350 Pro 5G",
                    "Dual 50MP Samsung main & ultra-wide camera sensors",
                    "50MP high-res front selfie camera",
                    "Nothing OS 2.6 with zero pre-installed bloatware",
                ],
                "raw_specs": {
                    "SoC": "Dimensity 7350 Pro",
                    "Battery": "5,000 mAh / 50W",
                    "OS": "Clean Nothing OS (No ads)",
                    "Cameras": "50MP + 50MP + 50MP selfie",
                },
                "cost_score": 88.0,
                "performance_score": 81.0,
                "reliability_score": 84.0,
                "practical_score": 89.0,
                "risk_score": 83.0,
                "pros": ["Cleanest UI experience with no spam notifications", "Balanced 50MP camera setup"],
                "cons": ["No charger included in the retail box", "Plastic back prone to micro-scratches"],
            },
            {
                "id": "moto-edge-50-fusion",
                "name": "Motorola Edge 50 Fusion",
                "price": "₹22,999",
                "tagline": "IP68 water resistance champion with Sony LYT-700C OIS camera",
                "key_features": [
                    "IP68 Underwater dust & water resistance rating",
                    "Sony LYT-700C 50MP OIS sensor (Best low-light camera)",
                    "144Hz 3D Curved pOLED display",
                    "Snapdragon 7s Gen 2 with 5000mAh battery / 68W charger",
                ],
                "raw_specs": {
                    "SoC": "Snapdragon 7s Gen 2",
                    "Camera": "Sony LYT-700C OIS",
                    "Rating": "IP68 Certified",
                    "Price": "₹22,999 (Saves ₹7,000)",
                },
                "cost_score": 96.0,
                "performance_score": 75.0,
                "reliability_score": 86.0,
                "practical_score": 87.0,
                "risk_score": 85.0,
                "pros": ["Saves ₹7,000 while offering IP68 waterproofing", "Class-leading camera image processing"],
                "cons": ["Curved glass is more fragile on edge drops", "Motorola software updates are slower"],
            },
        ],
    },
    {
        "id": "cloud-db",
        "title": "Cloud Database Architecture: Postgres vs NoSQL vs Serverless",
        "short_title": "Cloud Database",
        "category": "Software & DevOps",
        "icon": "☁️",
        "budget": "Early-Stage Startup ($0-$200/mo)",
        "description": (
            "Choosing the foundational database architecture for a modern SaaS web & mobile application "
            "with user authentication, realtime feeds, relational billing data, and rapid feature iteration."
        ),
        "user_weights": {
            "cost": 0.25,
            "performance": 0.25,
            "reliability": 0.25,
            "practical": 0.20,
            "risk": 0.05,
        },
        "options": [
            {
                "id": "supabase",
                "name": "Supabase (Managed PostgreSQL)",
                "price": "$25 / month (Pro)",
                "tagline": "Full SQL power, Row-Level Security, instant Auth, and realtime websockets",
                "key_features": [
                    "Standard PostgreSQL with pgvector for AI embeddings",
                    "Built-in JWT auth, Row Level Security (RLS), and Edge Functions",
                    "Open-source core prevents aggressive vendor lock-in",
                ],
                "raw_specs": {
                    "Engine": "PostgreSQL 15+",
                    "Lock-in": "Low (Self-hostable)",
                    "Auth": "Integrated",
                    "Realtime": "CDC via Postgres WAL",
                },
                "cost_score": 88.0,
                "performance_score": 86.0,
                "reliability_score": 89.0,
                "practical_score": 92.0,
                "risk_score": 90.0,
                "pros": ["Relational integrity + vector support out of the box", "Exportable dump anytime without migration pain"],
                "cons": ["Compute scaling requires manual tier upgrades at high loads"],
            },
            {
                "id": "firebase-firestore",
                "name": "Firebase Firestore (NoSQL)",
                "price": "Pay-as-you-go ($0-$50/mo)",
                "tagline": "True serverless NoSQL with zero DevOps and instant mobile SDKs",
                "key_features": [
                    "Auto-scaling document store with seamless offline client cache",
                    "Direct client-to-database SDKs with security rules",
                    "Native Google Cloud ecosystem integration",
                ],
                "raw_specs": {
                    "Engine": "Google Cloud NoSQL",
                    "Lock-in": "High (Proprietary)",
                    "DevOps": "Zero config",
                    "Writes": "1 write/sec per document limit",
                },
                "cost_score": 84.0,
                "performance_score": 80.0,
                "reliability_score": 93.0,
                "practical_score": 85.0,
                "risk_score": 74.0,
                "pros": ["Fastest prototype launch for mobile front-end developers", "Rock-solid 99.999% Google multi-region availability"],
                "cons": ["High vendor lock-in; complex relational queries and aggregations become expensive anti-patterns"],
            },
            {
                "id": "aws-aurora",
                "name": "AWS Aurora Serverless v2",
                "price": "$60 - $180 / month",
                "tagline": "Enterprise multi-AZ auto-scaling relational powerhouse",
                "key_features": [
                    "Sub-second compute scaling from 0.5 to 128 ACUs",
                    "6-way storage replication across 3 Availability Zones",
                    "High-volume transaction throughput with automated backups",
                ],
                "raw_specs": {
                    "Engine": "MySQL / PostgreSQL Compatible",
                    "Scale": "0.5 to 128 ACUs",
                    "SLA": "99.99%",
                    "Cost": "Higher base cost",
                },
                "cost_score": 68.0,
                "performance_score": 94.0,
                "reliability_score": 96.0,
                "practical_score": 75.0,
                "risk_score": 92.0,
                "pros": ["Virtually unkillable enterprise durability and massive concurrent connection handling"],
                "cons": ["High minimum baseline cost for a bootstrapping startup", "Steeper AWS IAM and VPC networking learning curve"],
            },
        ],
    },
    {
        "id": "career-choice",
        "title": "Career Dilemma: Series-A AI Startup vs Tier-1 Tech MNC",
        "short_title": "Career Dilemma",
        "category": "Career & Life",
        "icon": "💼",
        "budget": "Career Opportunity",
        "description": (
            "A mid-level software engineer with 3 years experience deciding between a fast-moving "
            "Series-A Generative AI startup offer versus a prestigious Tier-1 MNC offering stability."
        ),
        "user_weights": {
            "cost": 0.20,
            "performance": 0.30,
            "reliability": 0.30,
            "practical": 0.15,
            "risk": 0.05,
        },
        "options": [
            {
                "id": "startup-ai",
                "name": "Series-A AI Startup (Lead Engineer Track)",
                "price": "₹28 LPA + 0.4% Equity ($80k paper value)",
                "tagline": "High agency, direct product ownership, 10x learning slope",
                "key_features": [
                    "Direct mentorship under ex-Google/Stanford founders",
                    "Build LLM pipelines and production distributed infra from scratch",
                    "Potential 5x-20x equity liquidity event if startup scales",
                ],
                "raw_specs": {
                    "Compensation": "₹28 LPA + Equity",
                    "Learning Slope": "Extremely High",
                    "Work-Life": "55-60 hrs/week",
                    "Job Security": "Runway 22 months",
                },
                "cost_score": 86.0,
                "performance_score": 94.0,
                "reliability_score": 68.0,
                "practical_score": 70.0,
                "risk_score": 65.0,
                "pros": ["Massive career acceleration into AI leadership", "Meaningful equity upside"],
                "cons": ["Startup runway risk; unpredictable work hours and stress during launch cycles"],
            },
            {
                "id": "tech-mnc",
                "name": "Global Tech MNC (Senior SDE-2)",
                "price": "₹35 LPA Total CTC (₹26L Base + ₹9L RSUs)",
                "tagline": "Golden resume brand, predictable 40-hr weeks, deep domain scale",
                "key_features": [
                    "Working on systems handling 100M+ DAUs",
                    "Comprehensive health insurance, WFH stipend, structured promotions",
                    "Vested liquid public stocks with zero valuation uncertainty",
                ],
                "raw_specs": {
                    "Compensation": "₹35 LPA (Liquid)",
                    "Learning Slope": "Specialized / Slow",
                    "Work-Life": "38-42 hrs/week",
                    "Job Security": "Very High",
                },
                "cost_score": 92.0,
                "performance_score": 82.0,
                "reliability_score": 93.0,
                "practical_score": 90.0,
                "risk_score": 92.0,
                "pros": ["Guaranteed liquid wealth and great work-life balance", "Prestigious tier-1 resume stamp"],
                "cons": ["Slower bureaucratic promotions and smaller individual product impact"],
            },
        ],
    },
]


# ==============================================================================
# BATTLE SIMULATION & SCORING LOGIC
# ==============================================================================

def normalize_weights(raw_weights: dict[str, float] | None) -> dict[str, float]:
    """Ensure weights sum to 1.0, using defaults if invalid."""
    defaults = {
        "cost": 0.25,
        "performance": 0.25,
        "reliability": 0.20,
        "practical": 0.20,
        "risk": 0.10,
    }
    if not isinstance(raw_weights, dict):
        return defaults
    cleaned = {}
    for key in defaults:
        val = raw_weights.get(key, defaults[key])
        try:
            val = float(val)
            if val < 0 or math.isnan(val) or math.isinf(val):
                val = 0.0
        except (ValueError, TypeError):
            val = defaults[key]
        cleaned[key] = val

    total = sum(cleaned.values())
    if total <= 0 or math.isnan(total) or math.isinf(total):
        return defaults
    return {k: round(v / total, 4) for k, v in cleaned.items()}


def calculate_option_score(option: OptionSpec, weights: dict[str, float]) -> float:
    """Calculate weighted composite score (0-100) for an option."""
    composite = (
        option.cost_score * weights.get("cost", 0.2)
        + option.performance_score * weights.get("performance", 0.2)
        + option.reliability_score * weights.get("reliability", 0.2)
        + option.practical_score * weights.get("practical", 0.2)
        + option.risk_score * weights.get("risk", 0.2)
    )
    return round(composite, 2)


def generate_agent_pitches(
    agents: list[AgentPersona],
    options: list[OptionSpec],
    scenario_title: str,
    budget: str,
) -> list[AgentPitch]:
    """Generate persuasive pitches and rankings for each agent."""
    pitches: list[AgentPitch] = []

    for agent in agents:
        agent_weights = agent.bias_weights
        ranked = []
        for opt in options:
            score = calculate_option_score(opt, agent_weights)
            ranked.append({
                "option_id": opt.id,
                "option_name": opt.name,
                "score": score,
                "price": opt.price,
                "tagline": opt.tagline,
            })
        ranked.sort(key=lambda x: x["score"], reverse=True)
        top_opt = next(o for o in options if o.id == ranked[0]["option_id"])
        top_pro = top_opt.pros[0] if top_opt.pros else (top_opt.key_features[0] if top_opt.key_features else top_opt.tagline)

        if agent.id == "pennywise":
            headline = f"Championing {top_opt.name}: Best financial prudence and value return."
            argument = (
                f"As the Budget Hawk, I prioritize getting the most out of every resource for '{scenario_title}' without falling for marketing hype. "
                f"**{top_opt.name}** ({top_opt.price}) delivers outstanding cost efficiency ({top_opt.cost_score}/100 value rating). "
                f"{top_pro}. "
                f"Paying an extra premium for incremental overhead that yields diminishing real-world gains is a trap. "
                f"This option protects your capital while satisfying the core requirements of your scenario."
            )
            metrics = [f"Value Rating: {top_opt.cost_score}/100", f"Price/Cost: {top_opt.price}"]

        elif agent.id == "turbomax":
            feat = top_opt.key_features[0] if top_opt.key_features else (top_opt.pros[0] if top_opt.pros else "Top-Tier Capability")
            headline = f"Backing {top_opt.name}: Maximum capability and zero compromises."
            argument = (
                f"Compromising on capability today guarantees bottleneck frustration tomorrow. **{top_opt.name}** possesses the highest "
                f"throughput and capability ceiling ({top_opt.performance_score}/100 performance score). "
                f"Under heavy multi-tasking, complex processing, or demanding workloads, it will not falter. "
                f"With {feat}, you are buying speed, headroom, and future-proof confidence."
            )
            metrics = [f"Performance Score: {top_opt.performance_score}/100", f"Key Edge: {feat}"]

        elif agent.id == "aegis":
            headline = f"Defending {top_opt.name}: Built to survive, minimal risk of failure."
            argument = (
                f"Flashy headline numbers mean nothing if an option suffers structural degradation, unexpected outages, or poor support. "
                f"**{top_opt.name}** scored highest on build integrity, failure resistance, and long-term reliability ({top_opt.reliability_score}/100) with a {top_opt.risk_score}/100 risk safety score. "
                f"It shields the user from unexpected downtime, expensive repairs, and early obsolescence."
            )
            metrics = [f"Reliability Index: {top_opt.reliability_score}/100", f"Risk Defense: {top_opt.risk_score}/100"]

        elif agent.id == "harmony":
            headline = f"Selecting {top_opt.name}: Superior day-to-day user satisfaction and ergonomics."
            argument = (
                f"Theoretical benchmarks matter far less than day-to-day usability and real-world friction. **{top_opt.name}** "
                f"delivers the finest real-world user experience ({top_opt.practical_score}/100 practical rating). "
                f"**{top_opt.tagline}**. Its intuitive operation, endurance, and ergonomic comfort make it an absolute pleasure for daily use without user fatigue."
            )
            metrics = [f"Practical Utility: {top_opt.practical_score}/100", f"Highlight: {top_opt.tagline}"]

        else:  # omnijudge
            headline = f"Synthesizing {top_opt.name}: The mathematically balanced consensus choice."
            argument = (
                f"Evaluating all 5 objective criteria across the entire candidate pool, **{top_opt.name}** emerges with "
                f"the most resilient multi-criteria equilibrium ({ranked[0]['score']}/100). It avoids critical pitfalls across cost, speed, durability, "
                f"and usability, offering the highest statistical utility for the user's budget/constraint of {budget} for '{scenario_title}'."
            )
            metrics = [f"Equilibrium Score: {ranked[0]['score']}/100", "Multi-Criteria Validated"]

        pitches.append(
            AgentPitch(
                agent_id=agent.id,
                agent_name=agent.name,
                agent_avatar=agent.avatar,
                theme_color=agent.theme_color,
                favorite_option_id=top_opt.id,
                favorite_option_name=top_opt.name,
                stance_headline=headline,
                argument=argument,
                highlighted_metrics=metrics,
                rankings=ranked,
            )
        )

    return pitches


def generate_rebuttals(
    pitches: list[AgentPitch],
    options: list[OptionSpec],
) -> list[RebuttalPoint]:
    """Generate cross-agent debate clashes and counter-arguments."""
    rebuttals: list[RebuttalPoint] = []
    opt_map = {o.id: o for o in options}

    # Find who picked what
    pitch_map = {p.agent_id: p for p in pitches}
    penny = pitch_map.get("pennywise")
    turbo = pitch_map.get("turbomax")
    aegis = pitch_map.get("aegis")
    harmony = pitch_map.get("harmony")

    # Clash 1: PennyWise attacks TurboMax's pick
    if penny and turbo and penny.favorite_option_id != turbo.favorite_option_id:
        target = opt_map.get(turbo.favorite_option_id)
        if target:
            target_con = target.cons[0] if target.cons else "the premium outlay yields diminishing returns for standard everyday needs"
            rebuttals.append(
                RebuttalPoint(
                    challenger_agent_id="pennywise",
                    challenger_name="PennyWise AI 🦅",
                    target_agent_id="turbomax",
                    target_name="TurboMax AI ⚡",
                    target_option_name=target.name,
                    clash_topic="Diminishing Returns & Budget Inflation",
                    critique=(
                        f"TurboMax wants you to spend heavily on {target.name} ({target.price}) for marginal benchmark bragging rights. "
                        f"Most users will only utilize peak capacity a fraction of the time! {target_con}. "
                        f"That extra money is better kept in savings or invested where it yields tangible returns."
                    ),
                    verdict="Overkill for standard real-world usage.",
                )
            )

    # Clash 2: TurboMax attacks PennyWise's pick
    if turbo and penny and turbo.favorite_option_id != penny.favorite_option_id:
        target = opt_map.get(penny.favorite_option_id)
        if target:
            target_con = target.cons[0] if target.cons else "cutting corners limits future expansion and capability headroom"
            rebuttals.append(
                RebuttalPoint(
                    challenger_agent_id="turbomax",
                    challenger_name="TurboMax AI ⚡",
                    target_agent_id="pennywise",
                    target_name="PennyWise AI 🦅",
                    target_option_name=target.name,
                    clash_topic="Underpowered Bottlenecks & Early Obsolescence",
                    critique=(
                        f"PennyWise's champion, {target.name}, cuts corners on compute throughput and capability headroom ({target.performance_score}/100). "
                        f"{target_con}. Under demanding workloads, this choice will face premature bottlenecks. "
                        f"Penny-pinching today leads to early replacement costs tomorrow!"
                    ),
                    verdict="High risk of premature slowdown.",
                )
            )

    # Clash 3: Aegis attacks Harmony's or TurboMax's pick
    if aegis and harmony and aegis.favorite_option_id != harmony.favorite_option_id:
        target = opt_map.get(harmony.favorite_option_id)
        if target:
            target_con = target.cons[0] if target.cons else "superficial comfort doesn't guarantee structural longevity"
            rebuttals.append(
                RebuttalPoint(
                    challenger_agent_id="aegis",
                    challenger_name="Aegis AI 🛡️",
                    target_agent_id="harmony",
                    target_name="Harmony AI 🎯",
                    target_option_name=target.name,
                    clash_topic="Long-term Durability vs Superficial Comfort",
                    critique=(
                        f"Harmony is seduced by the surface aesthetics and short-term convenience of {target.name}. "
                        f"But examine the long-term stress tolerance and reliability score ({target.reliability_score}/100)! "
                        f"{target_con}. Flashy looks won't save you if structural wear or component failures strike after the honeymoon period."
                    ),
                    verdict="Hidden wear-and-tear vulnerability.",
                )
            )

    # Clash 4: Harmony defends with real-world practicality
    if harmony and aegis and harmony.favorite_option_id != aegis.favorite_option_id:
        target = opt_map.get(aegis.favorite_option_id)
        if target:
            rebuttals.append(
                RebuttalPoint(
                    challenger_agent_id="harmony",
                    challenger_name="Harmony AI 🎯",
                    target_agent_id="aegis",
                    target_name="Aegis AI 🛡️",
                    target_option_name=target.name,
                    clash_topic="Ergonomic Drag & Day-to-Day User Experience",
                    critique=(
                        f"Aegis is recommending {target.name} as if preparing for an extreme worst-case bunker! "
                        f"In reality, daily usability ({target.practical_score}/100) and user comfort dictate true long-term satisfaction. "
                        f"An excessively rigid, bulky, or Spartan option causes continuous daily friction regardless of its defensive ratings."
                    ),
                    verdict="Too rigid and Spartan for modern daily life.",
                )
            )

    # If all agents agreed or few clashes, add a constructive synthesis clash
    if len(rebuttals) < 2 and len(options) >= 2:
        top_pick = options[0]
        runner_up = options[1]
        rebuttals.append(
            RebuttalPoint(
                challenger_agent_id="omnijudge",
                challenger_name="OmniJudge AI ⚖️",
                target_agent_id="pennywise",
                target_name="All Specialized Agents",
                target_option_name=runner_up.name,
                clash_topic="Holistic Value Optimization",
                critique=(
                    f"While {runner_up.name} holds clear appeal in specific sub-domains, {top_pick.name} "
                    f"strikes the superior composite equilibrium across both short-term performance and multi-year ownership."
                ),
                verdict="Balanced trade-off favors the top overall composite.",
            )
        )

    return rebuttals


def synthesize_arbiter_verdict(
    options: list[OptionSpec],
    composite_scores: list[dict[str, Any]],
    user_weights: dict[str, float],
    scenario_title: str,
    budget: str,
) -> GrandArbiterVerdict:
    """Generate final grand arbiter verdict and nuanced decision breakdown."""
    if not composite_scores:
        raise ValueError("Cannot synthesize verdict without scores")

    ranked = sorted(composite_scores, key=lambda x: x["composite_score"], reverse=True)
    winner_dict = ranked[0]
    runner_up_dict = ranked[1] if len(ranked) > 1 else ranked[0]

    opt_map = {o.id: o for o in options}
    winner_opt = opt_map[winner_dict["id"]]
    runner_opt = opt_map[runner_up_dict["id"]]

    score_diff = winner_dict["composite_score"] - runner_up_dict["composite_score"]
    if score_diff >= 8.0:
        confidence = "Decisive Recommendation (High Statistical Margin)"
    elif score_diff >= 3.0:
        confidence = "Strong Recommendation (Clear Overall Advantage)"
    else:
        confidence = "Close Battle (Competitive Contenders)"

    verdict_summary = (
        f"After multi-agent cross-examination across cost efficiency, performance capability, "
        f"reliability, user ergonomics, and longevity, **{winner_opt.name}** claims the #1 position "
        f"with a composite score of {winner_dict['composite_score']}/100. It presents the most well-rounded "
        f"package within your {budget} constraints for '{scenario_title}'."
    )

    winner_pro = winner_opt.pros[0] if winner_opt.pros else "Consistently strong performance across all evaluation dimensions"
    key_reasons = [
        f"Dominates key user priorities: Outstanding {winner_opt.tagline.lower()}.",
        f"Balanced trade-offs: Maintains a {winner_opt.practical_score}/100 practical utility score alongside {winner_opt.performance_score}/100 capability and {winner_opt.cost_score}/100 value.",
        f"Defended against cross-agent challenges: Survived budget, durability, and daily utility stress tests ({winner_pro}).",
    ]

    runner_edge = runner_opt.pros[0] if runner_opt.pros else runner_opt.tagline
    alt_condition = (
        f"Choose {runner_opt.name} ({runner_opt.price}) instead if you strictly prioritize {runner_edge.lower()}."
    )

    winner_gain = winner_opt.pros[0] if winner_opt.pros else "Best-in-class everyday experience, dependable execution, and balanced modern performance."
    winner_give_up = winner_opt.cons[0] if winner_opt.cons else f"Slightly lower specialized peak ratings compared to {runner_opt.name}."
    trade_offs = [
        {
            "dimension": "What You Gain",
            "detail": winner_gain,
        },
        {
            "dimension": "What You Give Up",
            "detail": winner_give_up,
        },
    ]

    # Generate personalized buyer personas
    who_should_pick = []
    who_should_pick.append({
        "persona": "The All-Rounder (Best Overall)",
        "recommendation": winner_opt.name,
        "why": f"Optimal composite balance across capability, daily ergonomics, and reliability ({winner_pro}).",
    })
    if runner_opt.id != winner_opt.id:
        runner_why = runner_opt.pros[0] if runner_opt.pros else f"Maximum dedicated focus on {runner_opt.tagline}."
        who_should_pick.append({
            "persona": "The Dedicated Specialist / Pragmatist",
            "recommendation": runner_opt.name,
            "why": runner_why,
        })
    if len(options) >= 3:
        third_opt = options[2]
        third_why = third_opt.pros[0] if third_opt.pros else (third_opt.key_features[0] if third_opt.key_features else "Fulfilling baseline requirements with minimum expenditure.")
        who_should_pick.append({
            "persona": "The Focused Alternative / Value Seeker",
            "recommendation": third_opt.name,
            "why": f"Select this if your requirements specifically center on {third_why}.",
        })

    return GrandArbiterVerdict(
        winner_option_id=winner_opt.id,
        winner_option_name=winner_opt.name,
        winner_score=winner_dict["composite_score"],
        confidence_level=confidence,
        verdict_summary=verdict_summary,
        key_reasons=key_reasons,
        best_alternative_id=runner_opt.id,
        best_alternative_name=runner_opt.name,
        alternative_condition=alt_condition,
        trade_off_analysis=trade_offs,
        who_should_pick_what=who_should_pick,
    )


def run_battle(
    scenario_title: str,
    scenario_description: str,
    budget: str,
    raw_options: list[dict[str, Any]],
    raw_weights: dict[str, float] | None = None,
) -> BattleResult:
    """Execute the full AI Decision Battle simulation."""
    if not isinstance(raw_options, list) or len(raw_options) < 2:
        raise ValueError("At least 2 options are required for an AI Decision Battle.")

    for opt in raw_options:
        if not isinstance(opt, dict):
            raise ValueError("Each option must be a dictionary with specification details.")

    weights = normalize_weights(raw_weights)

    def safe_score(val: Any, default: float = 70.0) -> float:
        try:
            num = float(val)
            if math.isnan(num) or math.isinf(num):
                return default
            return max(0.0, min(100.0, num))
        except (ValueError, TypeError):
            return default

    # Convert to OptionSpec objects
    option_specs: list[OptionSpec] = []
    for opt in raw_options:
        name_str = str(opt.get("name") or "Unnamed Option").strip()
        slug_default = re.sub(r"[^a-z0-9]+", "-", name_str.lower()).strip("-") or "option"
        opt_id = str(opt.get("id") or slug_default)

        spec = OptionSpec(
            id=opt_id,
            name=name_str,
            price=str(opt.get("price") or "N/A"),
            tagline=str(opt.get("tagline") or ""),
            key_features=list(opt.get("key_features") or []),
            raw_specs=dict(opt.get("raw_specs") or {}),
            cost_score=safe_score(opt.get("cost_score"), 70.0),
            performance_score=safe_score(opt.get("performance_score"), 70.0),
            reliability_score=safe_score(opt.get("reliability_score"), 70.0),
            practical_score=safe_score(opt.get("practical_score"), 70.0),
            risk_score=safe_score(opt.get("risk_score"), 70.0),
            pros=list(opt.get("pros") or []),
            cons=list(opt.get("cons") or []),
        )
        option_specs.append(spec)

    # Calculate user composite scores
    composite_scores = []
    for opt in option_specs:
        score = calculate_option_score(opt, weights)
        composite_scores.append({
            "id": opt.id,
            "name": opt.name,
            "price": opt.price,
            "composite_score": score,
            "cost_score": opt.cost_score,
            "performance_score": opt.performance_score,
            "reliability_score": opt.reliability_score,
            "practical_score": opt.practical_score,
            "risk_score": opt.risk_score,
            "tagline": opt.tagline,
            "pros": opt.pros,
            "cons": opt.cons,
        })
    composite_scores.sort(key=lambda x: x["composite_score"], reverse=True)

    # 1. Agent Pitches
    pitches = generate_agent_pitches(AGENTS, option_specs, scenario_title, budget)

    # 2. Rebuttals & Clashes
    rebuttals = generate_rebuttals(pitches, option_specs)

    # 3. Grand Arbiter Verdict
    verdict = synthesize_arbiter_verdict(
        option_specs, composite_scores, weights, scenario_title, budget
    )

    criteria_list = [
        {"key": "cost", "label": "Cost & Value Efficiency", "weight": weights["cost"], "description": "Upfront price, maintenance, and TCO"},
        {"key": "performance", "label": "Performance & Capability", "weight": weights["performance"], "description": "Processing speed, power, and benchmarks"},
        {"key": "reliability", "label": "Reliability & Build Quality", "weight": weights["reliability"], "description": "Chassis durability, failure rates, and thermals"},
        {"key": "practical", "label": "Practical Fit & Ergonomics", "weight": weights["practical"], "description": "Battery life, display quality, and daily comfort"},
        {"key": "risk", "label": "Risk & Longevity Defense", "weight": weights["risk"], "description": "Future-proofing and resistance to obsolescence"},
    ]

    return BattleResult(
        scenario_title=scenario_title,
        scenario_description=scenario_description,
        budget=budget,
        options=[asdict(o) for o in option_specs],
        criteria=criteria_list,
        agent_pitches=[asdict(p) for p in pitches],
        clash_rebuttals=[asdict(r) for r in rebuttals],
        composite_scores=composite_scores,
        arbiter_verdict=asdict(verdict),
    )


# ==============================================================================
# AI AUTO-GENERATOR FOR CUSTOM USER PROMPTS
# ==============================================================================

def generate_custom_battle_options(
    prompt: str,
    budget_constraint: str = "",
    api_key: str = "",
    api_base: str = "https://api.openai.com/v1",
    model: str = "gpt-4o-mini",
) -> dict[str, Any]:
    """Auto-generate options, specs, and criteria ratings given a user prompt.

    Supports OpenAI-compatible LLM if key is set, otherwise utilizes an intelligent
    deterministic heuristics parser to construct rich structured options.
    """
    clean_prompt = prompt.strip()
    if not clean_prompt:
        raise ValueError("Prompt cannot be empty")

    # If API key is available, attempt LLM generation with fallback
    if api_key:
        try:
            llm_result = _call_llm_for_options(clean_prompt, budget_constraint, api_key, api_base, model)
            if llm_result and "options" in llm_result:
                return llm_result
        except Exception as e:
            # Fall back to local heuristic generation
            pass

    return _heuristic_generate_options(clean_prompt, budget_constraint)


# ==============================================================================
# NLP CONTENDER EXTRACTION & DOMAIN KNOWLEDGE ENGINE
# ==============================================================================

def clean_trailing_context(text: str) -> tuple[str, str]:
    """Strip trailing prepositional phrases ('for 50km commute', 'under 50k') from option name."""
    m = re.search(r"\s+\b(for|in|under|after|with|on)\b\s+(.+)$", text, flags=re.IGNORECASE)
    if m:
        main_part = text[:m.start()].strip()
        context_part = m.group(0).strip()
        if len(main_part) >= 2 and (text.count("(") == text.count(")")):
            return main_part, context_part
    return text, ""


def extract_contenders_from_prompt(prompt: str) -> tuple[list[str], str]:
    """Extract distinct contender names and scenario context from user dilemma."""
    clean = prompt.strip().rstrip("?.!")
    clean = re.sub(
        r"^(?:which(?:\s+one)?\s+(?:is\s+)?better\s*[:-]?|should\s+i\s+(?:choose|buy|pick|take|join)\s+|"
        r"(?:decide|decision)\s+(?:on\s+)?|choose\s+|compare\s+|evaluating\s+|"
        r"what\s+(?:should\s+i\s+choose|is\s+better)\s*[:-]?)\s*",
        "",
        clean,
        flags=re.IGNORECASE,
    ).strip()

    context = ""

    # Pattern 1: Splitting by " vs. ", " vs ", " versus ", " v/s "
    if re.search(r"\b(?:vs\.?|versus|v/s)\b", clean, flags=re.IGNORECASE):
        parts = re.split(r"\s+\b(?:vs\.?|versus|v/s)\b\s+", clean, flags=re.IGNORECASE)
        if len(parts) >= 2:
            last_clean, found_ctx = clean_trailing_context(parts[-1])
            parts[-1] = last_clean
            context = found_ctx
            candidates = [p.strip() for p in parts if p.strip()]
            return candidates, context

    # Pattern 2: "between X and Y"
    m_between = re.search(r"\bbetween\s+(.+?)\s+and\s+(.+)$", clean, flags=re.IGNORECASE)
    if m_between:
        p1 = m_between.group(1).strip()
        p2_raw = m_between.group(2).strip()
        p2_clean, found_ctx = clean_trailing_context(p2_raw)
        context = found_ctx
        return [p1, p2_clean], context

    # Pattern 3: "X or Y" (or "X, Y or Z")
    if re.search(r"\bor\b", clean, flags=re.IGNORECASE):
        parts = re.split(r",\s*(?:or\s+)?|\s+\bor\b\s+", clean, flags=re.IGNORECASE)
        if len(parts) >= 2:
            last_clean, found_ctx = clean_trailing_context(parts[-1])
            parts[-1] = last_clean
            context = found_ctx
            candidates = [p.strip() for p in parts if p.strip()]
            return candidates, context

    # Pattern 4: "Offer A and Offer B"
    if re.search(r"\b(offer\s+[a-z0-9]+|option\s+[a-z0-9]+)\b.*\band\b.*\b(offer\s+[a-z0-9]+|option\s+[a-z0-9]+)\b", clean, flags=re.IGNORECASE):
        parts = re.split(r"\s+\band\b\s+", clean, flags=re.IGNORECASE)
        if len(parts) >= 2:
            last_clean, found_ctx = clean_trailing_context(parts[-1])
            parts[-1] = last_clean
            context = found_ctx
            candidates = [p.strip() for p in parts if p.strip()]
            return candidates, context

    return [], ""


ENTITY_CATALOG: dict[str, dict[str, Any]] = {
    # Web Frameworks
    "react": {
        "name": "React.js",
        "tagline": "Component-driven agility with massive ecosystem & developer community",
        "price": "Open Source (Zero License)",
        "key_features": [
            "Virtual DOM with Concurrent React 18 rendering",
            "Unrivaled npm ecosystem (Next.js, Vite, Redux, Zustand, Tailwind)",
            "Declarative reusable component architecture with JSX",
        ],
        "cost_score": 96.0,
        "performance_score": 91.0,
        "reliability_score": 88.0,
        "practical_score": 93.0,
        "risk_score": 86.0,
        "pros": ["Dominant market share with top global hiring availability", "Unbounded flexibility across web, mobile, and server rendering"],
        "cons": ["Unopinionated design requires assembling custom build toolchains and state libraries"],
    },
    "angular": {
        "name": "Angular",
        "tagline": "Batteries-included enterprise TypeScript framework",
        "price": "Open Source (Zero License)",
        "key_features": [
            "Comprehensive out-of-the-box routing, forms, and HTTP client",
            "Strict TypeScript discipline and Dependency Injection",
            "Powerful reactive state streams powered by RxJS signals",
        ],
        "cost_score": 95.0,
        "performance_score": 88.0,
        "reliability_score": 95.0,
        "practical_score": 81.0,
        "risk_score": 93.0,
        "pros": ["Standardized conventions ideal for large engineering teams", "Enterprise-grade architectural stability with long-term support"],
        "cons": ["Steep learning curve with RxJS streams, decorators, and boilerplate"],
    },
    "vue": {
        "name": "Vue.js",
        "tagline": "Progressive, approachable framework with elegant single-file components",
        "price": "Open Source (Zero License)",
        "key_features": [
            "Intuitive Single File Components (.vue) with clean template syntax",
            "Fine-grained reactivity with Composition API",
            "Official first-party Pinia state management and Vue Router",
        ],
        "cost_score": 96.0,
        "performance_score": 90.0,
        "reliability_score": 89.0,
        "practical_score": 94.0,
        "risk_score": 85.0,
        "pros": ["Gentlest learning curve for modern frontend engineering", "First-party documentation and cohesive official tooling"],
        "cons": ["Smaller enterprise job market compared to React in some regions"],
    },
    "svelte": {
        "name": "Svelte / SvelteKit",
        "tagline": "Compile-time framework with zero-runtime overhead and blistering speed",
        "price": "Open Source (Zero License)",
        "key_features": [
            "Compiles code to tiny vanilla JavaScript without virtual DOM overhead",
            "Truly reactive variables with simple assignments (let count = 0)",
            "Built-in animations, transitions, and store management",
        ],
        "cost_score": 96.0,
        "performance_score": 95.0,
        "reliability_score": 86.0,
        "practical_score": 91.0,
        "risk_score": 82.0,
        "pros": ["Fastest runtime performance and smallest bundle payload", "Concise, joyful developer experience"],
        "cons": ["Smaller third-party component library ecosystem than React"],
    },
    # Programming Languages
    "python": {
        "name": "Python",
        "tagline": "Maximum developer velocity and dominant AI/data science ecosystem",
        "price": "Open Source (Zero License)",
        "key_features": [
            "Clean, expressive syntax accelerating feature prototyping",
            "Dominant AI/ML & NLP ecosystem (PyTorch, HuggingFace, scikit-learn)",
            "Vast backend web frameworks (FastAPI, Django, Flask)",
        ],
        "cost_score": 95.0,
        "performance_score": 72.0,
        "reliability_score": 86.0,
        "practical_score": 96.0,
        "risk_score": 88.0,
        "pros": ["Fastest time-to-market for prototypes and data pipelines", "Huge global community and vast hiring pool"],
        "cons": ["Lower raw single-threaded execution speed and higher memory usage"],
    },
    "go": {
        "name": "Go (Golang)",
        "tagline": "High-throughput compiled language built for concurrent microservices",
        "price": "Open Source (Zero License)",
        "key_features": [
            "Lightweight goroutines with channels for massive concurrent scaling",
            "Blazing-fast compilation to standalone static binaries",
            "Standard library with built-in production HTTP server and JSON parsing",
        ],
        "cost_score": 94.0,
        "performance_score": 92.0,
        "reliability_score": 92.0,
        "practical_score": 89.0,
        "risk_score": 91.0,
        "pros": ["Superior concurrency throughput with minimal memory footprint", "Simple language grammar promotes readable, maintainable code"],
        "cons": ["Lacks advanced functional idioms and specialized machine-learning libraries"],
    },
    "java": {
        "name": "Java",
        "tagline": "Enterprise-grade JVM powerhouse with battle-tested multi-threading",
        "price": "Open Source / Enterprise Support",
        "key_features": [
            "High-performance HotSpot JVM with mature garbage collection",
            "Industry-standard Spring Boot / Quarkus microservices ecosystem",
            "Strict object-oriented discipline and multi-threading models",
        ],
        "cost_score": 92.0,
        "performance_score": 89.0,
        "reliability_score": 95.0,
        "practical_score": 82.0,
        "risk_score": 94.0,
        "pros": ["Rock-solid enterprise stability across banking and corporate systems", "Massive ecosystem and high-throughput JVM tuning"],
        "cons": ["Higher memory overhead and more verbose boilerplate syntax"],
    },
    "rust": {
        "name": "Rust",
        "tagline": "Memory-safe systems language with zero-cost abstractions and C++ speed",
        "price": "Open Source (Zero License)",
        "key_features": [
            "Compile-time borrow checker guarantees memory safety without garbage collection",
            "Zero-cost abstractions with bare-metal execution speed",
            "Cargo package manager and built-in concurrency guarantees",
        ],
        "cost_score": 90.0,
        "performance_score": 98.0,
        "reliability_score": 97.0,
        "practical_score": 75.0,
        "risk_score": 94.0,
        "pros": ["Guaranteed memory safety without runtime garbage-collector pauses", "Uncompromising raw compute speed and low-level hardware control"],
        "cons": ["Steep learning curve mastering lifetimes and ownership"],
    },
    # Databases
    "postgresql": {
        "name": "PostgreSQL",
        "tagline": "Strict ACID relational compliance, advanced SQL, and battle-tested data integrity",
        "price": "Open Source / Managed Cloud",
        "key_features": [
            "Guaranteed ACID transaction compliance for monetary balances and ledgers",
            "Rich indexing (B-Tree, GIN, GiST) and JSONB document support",
            "Rock-solid open-source track record with zero vendor lock-in",
        ],
        "cost_score": 92.0,
        "performance_score": 89.0,
        "reliability_score": 98.0,
        "practical_score": 87.0,
        "risk_score": 96.0,
        "pros": ["Rock-solid financial-grade data integrity and rich SQL querying", "Native JSONB support bridges relational and document paradigms"],
        "cons": ["Horizontal write sharding is more complex than NoSQL native clusters"],
    },
    "mongodb": {
        "name": "MongoDB",
        "tagline": "Flexible JSON document model with rapid schema iteration and native sharding",
        "price": "Open Source / Atlas Cloud",
        "key_features": [
            "Flexible document schema accelerates early MVP iterations",
            "Native replica sets with automated horizontal sharding",
            "Aggregation pipeline and expressive JSON queries",
        ],
        "cost_score": 85.0,
        "performance_score": 88.0,
        "reliability_score": 87.0,
        "practical_score": 91.0,
        "risk_score": 82.0,
        "pros": ["Schema flexibility speeds up early product MVP development", "Native replica sets and horizontal distributed sharding"],
        "cons": ["Multi-document transactional latency and potential consistency tradeoffs"],
    },
    # Vehicles & Transportation
    "electric car": {
        "name": "Electric Vehicle (EV)",
        "tagline": "Zero tailpipe emissions, instant torque, and ultra-low running cost",
        "price": "Higher Purchase Price (Low Recurring TCO)",
        "key_features": [
            "High-voltage lithium-ion battery pack with regenerative braking",
            "Instant electric motor torque with silent cabin acoustics",
            "Home overnight charging at ~₹1.20 per kilometer",
        ],
        "cost_score": 92.0,
        "performance_score": 90.0,
        "reliability_score": 84.0,
        "practical_score": 76.0,
        "risk_score": 78.0,
        "pros": ["Extremely low cost per kilometer charging vs fossil fuels", "Minimal mechanical wear: no engine oil, spark plugs, or transmission"],
        "cons": ["Higher upfront showroom price", "Public highway fast-charging wait times and range anxiety on long road trips"],
    },
    "petrol car": {
        "name": "Petrol / ICE Vehicle",
        "tagline": "Ubiquitous 5-minute refueling and proven long-distance endurance",
        "price": "Lower Initial Purchase (High Fuel TCO)",
        "key_features": [
            "Internal combustion engine with multi-speed transmission",
            "Dense nationwide network of petrol pumps everywhere",
            "Mature aftermarket spare parts and independent mechanic coverage",
        ],
        "cost_score": 72.0,
        "performance_score": 82.0,
        "reliability_score": 88.0,
        "practical_score": 95.0,
        "risk_score": 86.0,
        "pros": ["Zero range anxiety with 5-minute refueling anywhere", "Lower initial purchase price and proven high resale value"],
        "cons": ["High recurring fuel bills vulnerable to petrol price hikes", "Tailpipe emissions and regular mechanical maintenance (oil, filters)"],
    },
    "hybrid": {
        "name": "Strong Hybrid Vehicle",
        "tagline": "Best of both worlds: electric efficiency with zero charging downtime",
        "price": "Mid-to-High Purchase Price",
        "key_features": [
            "Dual powertrain (Petrol Engine + Self-Charging Electric Motor)",
            "Outstanding fuel economy (22-28 km/l) in urban stop-and-go traffic",
            "Regenerative braking automatically recharges battery without plug-in cables",
        ],
        "cost_score": 85.0,
        "performance_score": 86.0,
        "reliability_score": 89.0,
        "practical_score": 93.0,
        "risk_score": 88.0,
        "pros": ["High fuel savings without relying on charging stations", "Silent low-speed electric drive with seamless petrol transition"],
        "cons": ["Higher initial sticker price than pure petrol models", "Dual powertrain packaging adds weight"],
    },
    # Smartphones
    "iphone": {
        "name": "Apple iPhone",
        "tagline": "Industry-leading 4K video, A-series chip, and tight iOS ecosystem",
        "price": "Premium Flagship (₹65,000 - ₹1,30,000)",
        "key_features": [
            "A-series Bionic processor with top single-core benchmarks",
            "Pro-grade 4K Dolby Vision video recording with Cinematic Mode",
            "5+ years of synchronized iOS updates and seamless Mac/Watch pairing",
        ],
        "cost_score": 76.0,
        "performance_score": 93.0,
        "reliability_score": 94.0,
        "practical_score": 89.0,
        "risk_score": 91.0,
        "pros": ["Class-leading video recording and top long-term resale value retention", "Smooth reliable operating system with zero bloatware"],
        "cons": ["Slower wired charging speeds and high initial purchase price"],
    },
    "samsung": {
        "name": "Samsung Galaxy",
        "tagline": "Dynamic 120Hz AMOLED display, versatile zoom cameras, and Galaxy AI",
        "price": "Flagship Android (₹65,000 - ₹1,20,000)",
        "key_features": [
            "120Hz LTPO Dynamic AMOLED 2X display with 2600 nits brightness",
            "Triple/Quad camera array with up to 10x optical telephoto zoom",
            "DeX desktop workstation mode and customized OneUI multi-tasking",
        ],
        "cost_score": 80.0,
        "performance_score": 91.0,
        "reliability_score": 89.0,
        "practical_score": 92.0,
        "risk_score": 88.0,
        "pros": ["Stunning display technology and versatile telephoto photography", "High multitasking flexibility and customization"],
        "cons": ["OneUI software carries duplicate pre-installed apps"],
    },
    # Career & Work
    "startup": {
        "name": "Early-Stage Tech Startup",
        "tagline": "Rapid ownership, explosive skill growth, and potential equity upside",
        "price": "Higher Risk / High Upside",
        "key_features": [
            "Broad scope across architectural decisions, product design, and deployment",
            "Flat organizational hierarchy with direct founder interaction",
            "Stock options (ESOPs) granting equity participation in company growth",
        ],
        "cost_score": 78.0,
        "performance_score": 94.0,
        "reliability_score": 70.0,
        "practical_score": 75.0,
        "risk_score": 65.0,
        "pros": ["Accelerated career trajectory wearing multiple hats across the entire stack", "Direct influence on company roadmap and high equity reward potential"],
        "cons": ["Less structured mentorship and higher company runway/funding risk"],
    },
    "mnc": {
        "name": "Tier-1 Tech MNC",
        "tagline": "Prestige brand recognition, structured mentorship, and stable compensation",
        "price": "Structured Compensation + Benefits",
        "key_features": [
            "Established engineering standards, formal code reviews, and global infrastructure",
            "Predictable work-life balance and comprehensive corporate healthcare benefits",
            "High resume pedigree opening future corporate doors",
        ],
        "cost_score": 88.0,
        "performance_score": 85.0,
        "reliability_score": 95.0,
        "practical_score": 86.0,
        "risk_score": 93.0,
        "pros": ["Strong brand value on resume and clear promotion ladders", "Comprehensive medical benefits and predictable work-life balance"],
        "cons": ["Hierarchical decision-making and slower individual impact"],
    },
    # Personal Finance & Real Estate
    "buy a house": {
        "name": "Buying a Home / Homeownership",
        "tagline": "Permanent residential security, capital appreciation, and emotional pride",
        "price": "Down Payment + 20-Year Mortgage",
        "key_features": [
            "Permanent physical shelter free from landlord lease terminations",
            "Creates a tangible hereditary wealth asset and pride of ownership",
            "Tax deductions on home loan principal (Sec 80C) and interest (Sec 24b)",
        ],
        "cost_score": 58.0,
        "performance_score": 83.0,
        "reliability_score": 95.0,
        "practical_score": 86.0,
        "risk_score": 72.0,
        "pros": ["Shielded from arbitrary rent hikes and landlord restrictions", "Creates a tangible hereditary real estate asset and pride of ownership"],
        "cons": ["Substantial down payment and registration charges lock up liquid net worth", "20-year EMI commitments reduce risk appetite to relocate"],
    },
    "rent": {
        "name": "Renting & Investing in Equity/Mutual Funds",
        "tagline": "Maximum career mobility, capital liquidity, and higher historical compounding",
        "price": "Monthly Rent + Systematic SIP",
        "key_features": [
            "Liquid capital deployed into equity index funds and mutual funds",
            "Complete freedom to relocate closer to work or changing life stages",
            "Zero responsibility for building repairs, property tax, or depreciation",
        ],
        "cost_score": 91.0,
        "performance_score": 92.0,
        "reliability_score": 78.0,
        "practical_score": 94.0,
        "risk_score": 82.0,
        "pros": ["Surplus capital invested in equity index funds historically outpaces property yields", "Flexibility to relocate closer to better job offers or schools"],
        "cons": ["Periodic lease renewal uncertainty and zero accumulated property equity"],
    },
    # Audio & Gadgets
    "sony wh-1000xm5": {
        "name": "Sony WH-1000XM5",
        "tagline": "Class-leading active noise cancellation with LDAC audiophile wireless",
        "price": "₹28,990",
        "key_features": [
            "Dual processor V1 & QN1 with 8 microphones for world-class ANC",
            "Lightweight 250g chassis with soft-fit leather for fatigue-free all-day wear",
            "30-hour battery life with multipoint pairing across Android, Windows, and Mac",
        ],
        "cost_score": 84.0,
        "performance_score": 93.0,
        "reliability_score": 87.0,
        "practical_score": 92.0,
        "risk_score": 88.0,
        "pros": ["World-class ANC and custom sound EQ tuning", "Featherlight 250g weight with all-day comfort"],
        "cons": ["Earcups do not fold inward into a compact travel footprint"],
    },
    "airpods max": {
        "name": "Apple AirPods Max",
        "tagline": "Luxury aluminum acoustics, spatial audio, and seamless Apple integration",
        "price": "₹59,900",
        "key_features": [
            "Anodized aluminum earcups with stainless steel telescopic arms",
            "Dynamic drivers with dual Apple H1 chips for computational audio",
            "Industry-best Transparency Mode and Spatial Audio with head tracking",
        ],
        "cost_score": 62.0,
        "performance_score": 94.0,
        "reliability_score": 90.0,
        "practical_score": 82.0,
        "risk_score": 85.0,
        "pros": ["Unmatched industrial build quality and best-in-class Transparency Mode", "Seamless instant pairing across Apple ecosystem devices"],
        "cons": ["Heavy 385g weight can cause downward head fatigue over long sessions", "Substantially higher price tier"],
    },
    # Fitness
    "gym": {
        "name": "Commercial Gym Membership",
        "tagline": "Full spectrum of heavy weights, specialized cable machines, and motivational atmosphere",
        "price": "₹15,000 - ₹25,000 / year",
        "key_features": [
            "Access to heavy barbells, squat racks, leg presses, and cable stations",
            "Surrounding environment of focused lifters boosts motivation and accountability",
            "Access to locker rooms, steam/sauna, and certified personal trainers",
        ],
        "cost_score": 75.0,
        "performance_score": 94.0,
        "reliability_score": 90.0,
        "practical_score": 80.0,
        "risk_score": 88.0,
        "pros": ["Comprehensive equipment for progressive overload and muscle hypertrophy", "Atmosphere of dedicated lifters boosts workout intensity"],
        "cons": ["Requires commuting in traffic and waiting for machines during rush hours"],
    },
    "home workout": {
        "name": "Home Workout Setup",
        "tagline": "Zero travel friction, complete schedule flexibility, and maximum privacy",
        "price": "₹10,000 One-Time Equipment",
        "key_features": [
            "Adjustable dumbbells, pull-up bar, resistance bands, and workout mat",
            "Zero commute time allows fitting intense sessions into any busy day",
            "Complete control over music, hygiene, and workout timing with zero wait",
        ],
        "cost_score": 95.0,
        "performance_score": 80.0,
        "reliability_score": 88.0,
        "practical_score": 97.0,
        "risk_score": 84.0,
        "pros": ["Zero commute friction saves 4-5 hours weekly", "One-time equipment cost saves thousands in ongoing gym fees"],
        "cons": ["Limited equipment footprint restricts advanced bodybuilding progression"],
    },
    # Education
    "mba": {
        "name": "MBA (Master of Business Administration)",
        "tagline": "Strategic management, cross-functional leadership, and executive networking",
        "price": "High Tuition + 2-Year Opportunity Cost",
        "key_features": [
            "Holistic business curriculum covering finance, marketing, strategy, and operations",
            "Extensive alumni network and on-campus recruitment by top consultancies/banks",
            "Case-method pedagogy developing executive decision-making under ambiguity",
        ],
        "cost_score": 68.0,
        "performance_score": 92.0,
        "reliability_score": 89.0,
        "practical_score": 87.0,
        "risk_score": 86.0,
        "pros": ["Opens lucrative career tracks in consulting, product management, and leadership", "Extensive alumni network and executive leadership visibility"],
        "cons": ["Substantial tuition fees and 2-year opportunity cost of foregone salary"],
    },
    "mtech": {
        "name": "M.Tech / MS (Specialized Engineering)",
        "tagline": "Deep technical specialization, R&D engineering, and high-tech innovation",
        "price": "Subsidized Tuition + Research Stipend",
        "key_features": [
            "Advanced research curriculum in AI, distributed systems, robotics, or VLSI",
            "Research assistantships and publishing in top academic/industry conferences",
            "Direct pipeline to specialized R&D labs and deep-tech engineering roles",
        ],
        "cost_score": 88.0,
        "performance_score": 89.0,
        "reliability_score": 92.0,
        "practical_score": 84.0,
        "risk_score": 90.0,
        "pros": ["Qualifies for specialized roles in AI, robotics, and systems architecture", "Lower tuition fees at premier institutes with research stipends"],
        "cons": ["Niche research focus may limit lateral transitions into general business functions"],
    },
}


def match_entity_catalog(name: str) -> dict[str, Any] | None:
    norm = name.strip().lower()
    # Normalize aliases
    alias_map = {
        "golang": "go",
        "postgres": "postgresql",
        "mongo": "mongodb",
        "ev": "electric car",
        "ice": "petrol car",
        "petrol": "petrol car",
        "diesel": "petrol car",
        "iphone 15": "iphone",
        "s24": "samsung",
        "galaxy": "samsung",
        "wh-1000xm5": "sony wh-1000xm5",
        "sony xm5": "sony wh-1000xm5",
        "buy house": "buy a house",
        "buying home": "buy a house",
        "buying flat": "buy a house",
        "gym workout": "gym",
        "gym membership": "gym",
        "home gym": "home workout",
        "masters": "mtech",
        "ms": "mtech",
    }
    mapped = alias_map.get(norm, norm)
    # 1. Exact match
    if mapped in ENTITY_CATALOG:
        item = dict(ENTITY_CATALOG[mapped])
        item["id"] = re.sub(r"[^a-z0-9]+", "-", item["name"].lower()).strip("-")
        return item

    # 2. Match longest keys first with word boundaries
    sorted_keys = sorted(ENTITY_CATALOG.keys(), key=lambda k: len(k), reverse=True)
    for key in sorted_keys:
        if re.search(rf"\b{re.escape(key)}\b", mapped) or key == mapped:
            item = dict(ENTITY_CATALOG[key])
            item["id"] = re.sub(r"[^a-z0-9]+", "-", item["name"].lower()).strip("-")
            return item

    return None


def generate_semantic_option(name: str, idx: int, domain_hint: str = "", budget: str = "") -> dict[str, Any]:
    """Dynamically generate distinct, realistic option specs for any arbitrary contender name."""
    clean_name = name.strip()
    slug = re.sub(r"[^a-z0-9]+", "-", clean_name.lower()).strip("-") or f"option-{idx+1}"

    # Deterministic variation based on name
    h = int(hashlib.md5(f"{clean_name.lower()}_{idx}".encode()).hexdigest()[:8], 16)

    archetypes = [
        {"role": "flagship", "perf": 91, "cost": 76, "rel": 88, "prac": 85, "risk": 87},
        {"role": "value", "perf": 82, "cost": 92, "rel": 86, "prac": 89, "risk": 85},
        {"role": "practical", "perf": 84, "cost": 84, "rel": 90, "prac": 93, "risk": 88},
        {"role": "specialist", "perf": 94, "cost": 72, "rel": 85, "prac": 82, "risk": 82},
    ]
    arch = archetypes[idx % len(archetypes)]

    def jitter(base: int, offset: int) -> float:
        delta = ((h >> (offset * 4)) % 7) - 3
        return float(max(55, min(97, base + delta)))

    cost_score = jitter(arch["cost"], 0)
    perf_score = jitter(arch["perf"], 1)
    rel_score = jitter(arch["rel"], 2)
    prac_score = jitter(arch["prac"], 3)
    risk_score = jitter(arch["risk"], 4)

    domain_label = domain_hint or "its domain"
    if arch["role"] == "flagship":
        tagline = f"High-capability premium pick with uncompromising performance in {domain_label}"
        price = budget if budget else "High Tier / Premium"
        pros = [f"Class-leading performance ({perf_score}/100) and feature completeness for {clean_name}", "High capability ceiling with zero bottleneck guarantees"]
        cons = ["Carries higher initial capital or setup expenditure"]
    elif arch["role"] == "value":
        tagline = f"Balanced cost-to-performance equilibrium for pragmatic users in {domain_label}"
        price = f"Balanced (~15-20% below {budget})" if budget else "Competitive Value Sweet-Spot"
        pros = [f"Exceptional value-for-money ({cost_score}/100) and low total cost of ownership", "Reliable execution of all core functional requirements"]
        cons = ["Lacks some niche cutting-edge specifications found in higher tiers"]
    elif arch["role"] == "practical":
        tagline = f"Superior real-world usability, comfort, and ergonomic convenience in {domain_label}"
        price = budget if budget else "Standard Market Tier"
        pros = [f"Superior day-to-day usability ({prac_score}/100) and low-friction workflow", "Proven track record with high user satisfaction"]
        cons = ["Moderate peak throughput compared to raw performance leaders"]
    else:
        tagline = f"Dedicated specialized capability tailored for advanced requirements in {domain_label}"
        price = budget if budget else "Specialized Tier"
        pros = [f"Exceptional specialized output in target use-cases ({perf_score}/100)", "Highly optimized for advanced requirements"]
        cons = ["Steeper learning curve or narrower operational focus"]

    return {
        "id": slug,
        "name": clean_name,
        "price": price,
        "tagline": tagline,
        "key_features": [
            f"Tailored architecture designed for {clean_name}",
            f"Optimized balance of performance ({perf_score}/100) and practicality ({prac_score}/100)",
            f"High reliability rating ({rel_score}/100) ensuring operational resilience",
        ],
        "cost_score": cost_score,
        "performance_score": perf_score,
        "reliability_score": rel_score,
        "practical_score": prac_score,
        "risk_score": risk_score,
        "pros": pros,
        "cons": cons,
    }


def _heuristic_generate_options(prompt: str, budget: str) -> dict[str, Any]:
    """Intelligent dynamic options generator for any custom user prompt."""
    lower = prompt.lower()
    budget_label = budget if budget else "Flexible / Best Value"

    # Step 1: Attempt to extract distinct contenders from the prompt
    extracted_candidates, context = extract_contenders_from_prompt(prompt)

    if len(extracted_candidates) >= 2:
        # Check domain context
        domain_hint = "Custom Dilemma"
        weights = {"cost": 0.25, "performance": 0.25, "reliability": 0.20, "practical": 0.20, "risk": 0.10}

        if any(k in lower for k in ["react", "angular", "vue", "svelte", "frontend", "framework", "web"]):
            domain_hint = "Web Frameworks & Frontend"
            weights = {"cost": 0.20, "performance": 0.30, "reliability": 0.20, "practical": 0.25, "risk": 0.05}
        elif any(k in lower for k in ["python", "go", "golang", "java", "rust", "c++", "backend", "language"]):
            domain_hint = "Programming Languages & Backend"
            weights = {"cost": 0.15, "performance": 0.35, "reliability": 0.25, "practical": 0.20, "risk": 0.05}
        elif any(k in lower for k in ["car", "ev", "petrol", "hybrid", "bike", "scooter", "commute", "vehicle"]):
            domain_hint = "Vehicles & Transport"
            weights = {"cost": 0.30, "performance": 0.20, "reliability": 0.20, "practical": 0.25, "risk": 0.05}
        elif any(k in lower for k in ["phone", "iphone", "samsung", "pixel", "oneplus", "mobile"]):
            domain_hint = "Smartphones & Mobile"
            weights = {"cost": 0.20, "performance": 0.30, "reliability": 0.20, "practical": 0.25, "risk": 0.05}
        elif any(k in lower for k in ["job", "career", "offer", "startup", "mnc", "remote"]):
            domain_hint = "Career & Professional Pathways"
            weights = {"cost": 0.20, "performance": 0.30, "reliability": 0.25, "practical": 0.20, "risk": 0.05}
        elif any(k in lower for k in ["buy", "rent", "house", "flat", "apartment", "invest", "sip"]):
            domain_hint = "Personal Finance & Living"
            weights = {"cost": 0.30, "performance": 0.20, "reliability": 0.25, "practical": 0.15, "risk": 0.10}
        elif any(k in lower for k in ["gym", "workout", "fitness", "health"]):
            domain_hint = "Health & Fitness Lifestyle"
            weights = {"cost": 0.25, "performance": 0.25, "reliability": 0.20, "practical": 0.25, "risk": 0.05}
        elif any(k in lower for k in ["mba", "mtech", "ms", "degree", "college"]):
            domain_hint = "Higher Education & Degrees"
            weights = {"cost": 0.25, "performance": 0.30, "reliability": 0.25, "practical": 0.15, "risk": 0.05}

        generated_options = []
        for idx, cand_name in enumerate(extracted_candidates):
            matched = match_entity_catalog(cand_name)
            if matched:
                generated_options.append(matched)
            else:
                generated_options.append(generate_semantic_option(cand_name, idx, domain_hint, budget_label))

        scenario_title = " vs ".join(extracted_candidates[:3])
        if len(extracted_candidates) > 3:
            scenario_title += f" (+{len(extracted_candidates) - 3} more)"

        desc = f"Multi-agent decision evaluation comparing {scenario_title}."
        if context:
            desc += f" Context constraint: {context}."

        return {
            "title": f"Decision: {scenario_title}",
            "description": desc,
            "budget": budget_label,
            "weights": weights,
            "options": generated_options,
        }

    # Step 2: Single-topic prompt handling with domain intelligence
    if any(k in lower for k in ["laptop", "computer", "pc", "macbook", "notebook"]):
        matched_budget = re.search(r"[₹$€£]?\s*(\d+[\d,]*\s*(?:k|lakh|thousand)?)", lower)
        b_str = budget if budget else (matched_budget.group(0).upper() if matched_budget else "₹55,000")
        if "gaming" in lower:
            return {
                "title": f"Gaming Laptop Selection: {prompt.capitalize()}",
                "description": f"Evaluating dedicated GPU gaming laptops tailored to '{prompt}' with budget target {b_str}.",
                "budget": b_str,
                "weights": {"cost": 0.20, "performance": 0.40, "reliability": 0.20, "practical": 0.15, "risk": 0.05},
                "options": [
                    {
                        "id": "asus-tuf-gaming",
                        "name": "ASUS TUF Gaming F15",
                        "price": b_str,
                        "tagline": "Intel Core i5-12500H with NVIDIA RTX 3050 GPU and 144Hz display",
                        "key_features": [
                            "Intel Core i5-12500H (12 Cores, 16 Threads, up to 4.5GHz)",
                            "NVIDIA GeForce RTX 3050 (4GB GDDR6, 75W TGP with MUX Switch)",
                            "15.6-inch FHD 144Hz IPS display with Adaptive Sync",
                            "16 GB DDR4 RAM (Expandable to 32GB) | 512 GB PCIe SSD",
                        ],
                        "cost_score": 84.0,
                        "performance_score": 92.0,
                        "reliability_score": 83.0,
                        "practical_score": 78.0,
                        "risk_score": 82.0,
                        "pros": ["Dedicated RTX GPU handles modern gaming and CUDA machine learning", "Dual-fan cooling with self-cleaning anti-dust tunnels"],
                        "cons": ["Heavier 2.2 kg weight with 4-5 hour battery life"],
                    },
                    {
                        "id": "lenovo-loq-15",
                        "name": "Lenovo LOQ 15 AMD",
                        "price": f"~5% below {b_str}",
                        "tagline": "AMD Ryzen 5 7640HS with 100% sRGB 144Hz screen and RTX graphics",
                        "key_features": [
                            "AMD Ryzen 5 7640HS (6 Cores, 12 Threads, Zen 4 4nm)",
                            "15.6-inch FHD 144Hz 100% sRGB 350-nits screen",
                            "16 GB DDR5 5600MHz RAM | 512 GB Gen4 SSD",
                        ],
                        "cost_score": 88.0,
                        "performance_score": 89.0,
                        "reliability_score": 87.0,
                        "practical_score": 82.0,
                        "risk_score": 85.0,
                        "pros": ["Color-accurate 100% sRGB screen for gaming and content creation", "Efficient 4nm AMD processor runs cooler"],
                        "cons": ["Bulky 230W power adapter brick"],
                    },
                    {
                        "id": "acer-nitro-v",
                        "name": "Acer Nitro V 15",
                        "price": f"Value Pick (~10% below {b_str})",
                        "tagline": "Maximum GPU gaming horsepower per rupee spent",
                        "key_features": [
                            "Intel Core i5-13420H with RTX 4050 6GB GDDR6 GPU",
                            "15.6-inch 144Hz display with dual intake fans",
                            "16 GB DDR5 RAM | 512 GB PCIe Gen4 SSD",
                        ],
                        "cost_score": 93.0,
                        "performance_score": 91.0,
                        "reliability_score": 79.0,
                        "practical_score": 75.0,
                        "risk_score": 80.0,
                        "pros": ["Next-gen RTX 4050 GPU delivers DLSS 3 frame generation", "Superb price-to-performance ratio"],
                        "cons": ["Plastic chassis and lower 45% NTSC color gamut display"],
                    },
                ],
            }
        return {
            "title": f"Laptop Selection: {prompt.capitalize()}",
            "description": f"Evaluating leading laptop models tailored to '{prompt}' with budget target {b_str}.",
            "budget": b_str,
            "weights": {"cost": 0.25, "performance": 0.30, "reliability": 0.15, "practical": 0.25, "risk": 0.05},
            "options": PRESETS[0]["options"],
        }

    if any(k in lower for k in ["phone", "mobile", "smartphone", "android", "iphone"]):
        return {
            "title": f"Smartphone Selection: {prompt.capitalize()}",
            "description": f"Multi-agent smartphone comparison for '{prompt}' with budget target {budget_label}.",
            "budget": budget_label,
            "weights": {"cost": 0.20, "performance": 0.30, "reliability": 0.20, "practical": 0.25, "risk": 0.05},
            "options": PRESETS[1]["options"],
        }

    if any(k in lower for k in ["database", "postgres", "sql", "backend", "cloud", "aws", "firebase", "supabase"]):
        return {
            "title": f"Cloud Architecture: {prompt.capitalize()}",
            "description": f"Comparing database platforms for '{prompt}'.",
            "budget": budget_label,
            "weights": {"cost": 0.25, "performance": 0.25, "reliability": 0.25, "practical": 0.20, "risk": 0.05},
            "options": PRESETS[2]["options"],
        }

    if any(k in lower for k in ["job", "career", "startup", "offer", "salary", "promotion"]):
        return {
            "title": f"Career Decision: {prompt.capitalize()}",
            "description": f"Evaluating career pathways for '{prompt}'.",
            "budget": "Career Opportunity",
            "weights": {"cost": 0.20, "performance": 0.30, "reliability": 0.30, "practical": 0.15, "risk": 0.05},
            "options": PRESETS[3]["options"],
        }

    if any(k in lower for k in ["keyboard"]):
        return {
            "title": f"Mechanical Keyboard Selection: {prompt.capitalize()}",
            "description": f"Multi-agent comparison of mechanical keyboards for typing, coding, and ergonomics.",
            "budget": budget_label,
            "weights": {"cost": 0.25, "performance": 0.25, "reliability": 0.20, "practical": 0.25, "risk": 0.05},
            "options": [
                {
                    "id": "keychron-q-series",
                    "name": "Keychron Custom Hot-Swap (Alu Chassis)",
                    "price": budget_label,
                    "tagline": "Full CNC aluminum body, double-gasket acoustic mount, and QMK/VIA support",
                    "key_features": [
                        "CNC machined solid aluminum chassis with sound absorbing foam",
                        "Hot-swappable PCB supporting 3-pin and 5-pin MX switches",
                        "QMK/VIA open-source firmware for complete keymap customization",
                    ],
                    "cost_score": 78.0,
                    "performance_score": 94.0,
                    "reliability_score": 93.0,
                    "practical_score": 87.0,
                    "risk_score": 90.0,
                    "pros": ["Exceptional deep acoustic sound profile and luxurious heavy aluminum chassis", "Infinite macro and layout customization across Mac and Windows"],
                    "cons": ["Heavy weight restricts portable backpack travel"],
                },
                {
                    "id": "logitech-mx-mechanical",
                    "name": "Logitech MX Mechanical Wireless",
                    "price": f"Balanced (~15% below {budget_label})",
                    "tagline": "Low-profile tactile switches, smart backlighting, and multi-device Flow",
                    "key_features": [
                        "Low-profile mechanical switches for reduced wrist travel angle",
                        "Bluetooth and Logi Bolt multi-device pairing across 3 devices",
                        "Smart proximity-sensing backlighting with long battery life",
                    ],
                    "cost_score": 88.0,
                    "performance_score": 87.0,
                    "reliability_score": 91.0,
                    "practical_score": 94.0,
                    "risk_score": 88.0,
                    "pros": ["Ultra-comfortable low-profile ergonomics without needing a wrist rest", "Flawless multi-device switching across laptop, tablet, and PC"],
                    "cons": ["Switches are soldered and cannot be swapped without desoldering"],
                },
                {
                    "id": "royal-kludge-rk",
                    "name": "Royal Kludge Hot-Swap Entry Board",
                    "price": f"Value Pick (~35% below {budget_label})",
                    "tagline": "Triple-mode connectivity (2.4G/BT/Type-C) with hot-swap switches",
                    "key_features": [
                        "Hot-swappable mechanical switches with pre-lubed stabilizers",
                        "Triple connectivity: 2.4GHz wireless dongle, Bluetooth 5.0, and USB-C",
                        "Compact 75% layout retaining dedicated arrow and function keys",
                    ],
                    "cost_score": 95.0,
                    "performance_score": 79.0,
                    "reliability_score": 82.0,
                    "practical_score": 86.0,
                    "risk_score": 81.0,
                    "pros": ["Unbeatable price-to-feature value with hot-swap flexibility", "Lightweight portable footprint"],
                    "cons": ["Plastic chassis has more hollow acoustics out of the box"],
                },
            ],
        }

    # Universal structured generator for any other topic
    words = [w.capitalize() for w in re.findall(r"[a-zA-Z0-9]+", prompt)[:4]]
    topic = " ".join(words) or "Decision Problem"

    return {
        "title": f"AI Battle: {prompt[:60]}",
        "description": f"Multi-criteria AI evaluation for: '{prompt}'.",
        "budget": budget_label,
        "weights": {"cost": 0.25, "performance": 0.25, "reliability": 0.20, "practical": 0.20, "risk": 0.10},
        "options": [
            generate_semantic_option(f"Premium Tier ({topic})", 0, topic, budget_label),
            generate_semantic_option(f"Sweet-Spot Value ({topic})", 1, topic, budget_label),
            generate_semantic_option(f"Agile Economy ({topic})", 2, topic, budget_label),
        ],
    }


def _call_llm_for_options(
    prompt: str,
    budget: str,
    api_key: str,
    api_base: str,
    model: str,
) -> dict[str, Any] | None:
    """Invoke OpenAI-compatible API to generate JSON options."""
    system_prompt = (
        "You are the AI Decision Battle Generator. Given a user decision scenario and budget, "
        "output 3 or 4 competitive, realistic options formatted in valid JSON matching this schema:\n"
        "{\n"
        '  "title": "Scenario Title",\n'
        '  "description": "Short scenario description",\n'
        '  "budget": "Budget string",\n'
        '  "weights": {"cost": 0.25, "performance": 0.25, "reliability": 0.2, "practical": 0.2, "risk": 0.1},\n'
        '  "options": [\n'
        '    {\n'
        '      "id": "slug-name",\n'
        '      "name": "Full Option Name",\n'
        '      "price": "Price or Cost",\n'
        '      "tagline": "Catchy punchy summary",\n'
        '      "key_features": ["Feature 1", "Feature 2", "Feature 3"],\n'
        '      "cost_score": 85,\n'
        '      "performance_score": 80,\n'
        '      "reliability_score": 80,\n'
        '      "practical_score": 85,\n'
        '      "risk_score": 80,\n'
        '      "pros": ["Pro 1", "Pro 2"],\n'
        '      "cons": ["Con 1", "Con 2"]\n'
        "    }\n"
        "  ]\n"
        "}\n"
        "All scores must be integers or floats between 40 and 100. Return pure JSON only."
    )
    user_msg = f"Decision Scenario: {prompt}\nBudget / Constraint: {budget or 'Not specified'}"

    req_payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.5,
    }
    req_data = json.dumps(req_payload).encode("utf-8")
    req = urllib.request.Request(
        f"{api_base}/chat/completions",
        data=req_data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=12) as response:
        res_json = json.loads(response.read().decode("utf-8"))
        content = res_json["choices"][0]["message"]["content"]
        # Extract json block if surrounded by markdown fences
        json_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", content, re.DOTALL)
        raw_json = json_match.group(1) if json_match else content
        return json.loads(raw_json)


def export_battle_markdown(battle: BattleResult) -> str:
    """Generate comprehensive Markdown report of the AI Decision Battle."""
    v = battle.arbiter_verdict or {}
    lines = [
        f"# 🥊 AI Decision Battle Report: {battle.scenario_title}",
        f"**Budget / Constraint:** {battle.budget}  ",
        f"**Scenario Context:** {battle.scenario_description}",
        "",
        "---",
        "",
        "## 🏆 Grand Arbiter Verdict",
        f"**Winner:** {v.get('winner_option_name', 'Top Pick')} (Composite Score: {v.get('winner_score', 'N/A')}/100)  ",
        f"**Confidence Level:** {v.get('confidence_level', 'Evaluated')}  ",
        "",
        f"> {v.get('verdict_summary', 'Evaluation complete.')}",
        "",
        "### Key Deciding Factors:",
    ]
    for r in v.get("key_reasons", []):
        lines.append(f"- {r}")

    if v.get("best_alternative_name"):
        lines.extend([
            "",
            f"### Best Alternative:",
            f"**{v.get('best_alternative_name')}** — *{v.get('alternative_condition', '')}*",
        ])

    lines.extend([
        "",
        "---",
        "",
        "## 📊 Multi-Criteria Composite Scoreboard",
        "| Rank | Option | Price | Composite Score | Cost | Performance | Reliability | Practical | Risk |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])

    for i, s in enumerate(battle.composite_scores, start=1):
        lines.append(
            f"| #{i} | **{s.get('name', 'Option')}** | {s.get('price', 'N/A')} | **{s.get('composite_score', 'N/A')}** | "
            f"{s.get('cost_score', '-')} | {s.get('performance_score', '-')} | {s.get('reliability_score', '-')} | "
            f"{s.get('practical_score', '-')} | {s.get('risk_score', '-')} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 🦅 Agent Stand & Pitches",
    ])
    for pitch in battle.agent_pitches:
        lines.extend([
            f"### {pitch.get('agent_avatar', '🤖')} {pitch.get('agent_name', 'Agent')} ({pitch.get('favorite_option_name', 'Champion')})",
            f"**Stance:** {pitch.get('stance_headline', '')}  ",
            str(pitch.get("argument", "")),
            "",
        ])

    lines.extend([
        "---",
        "",
        "## 🔥 Cross-Fire Debate & Rebuttals",
    ])
    for reb in battle.clash_rebuttals:
        lines.extend([
            f"#### {reb.get('challenger_name', 'Challenger')} vs {reb.get('target_name', 'Target')} (Target: {reb.get('target_option_name', 'Option')})",
            f"**Topic:** *{reb.get('clash_topic', 'Trade-off')}*  ",
            f"> \"{reb.get('critique', '')}\"",
            f"**Verdict:** {reb.get('verdict', '')}",
            "",
        ])

    who_list = v.get("who_should_pick_what", [])
    if who_list:
        lines.extend([
            "---",
            "",
            "## 👤 Who Should Buy What",
        ])
        for w in who_list:
            lines.append(f"- **{w.get('persona', 'Buyer')}:** Pick **{w.get('recommendation', 'Winner')}** — {w.get('why', '')}")

    lines.append("\n*Generated by AI Decision Battle Platform.*")
    return "\n".join(lines)
