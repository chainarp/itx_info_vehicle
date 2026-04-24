# Blueprint: As-Is & To-Be Analysis
## ระบบข้อมูลยานพาหนะและอะไหล่ (Master Data)

> **Module**: `itx_info_vehicle` (Odoo 19)
> **Company**: บริษัท ดี พี เซอร์เวย์ แอนด์ลอว์ จำกัด (DP Survey & Law Co., Ltd.)
> **Prepared by**: Chainaris Padungkul + Claude AI
> **Date**: 2026-04-19
> **Version**: 1.0

---

## สารบัญ

1. [Executive Summary](#1-executive-summary)
2. [As-Is: กระบวนการปัจจุบัน](#2-as-is-กระบวนการปัจจุบัน)
3. [To-Be: ระบบใหม่](#3-to-be-ระบบใหม่)
4. [Feature Matrix](#4-feature-matrix)
5. [Workflow Comparison](#5-workflow-comparison)
6. [Module Breakdown](#6-module-breakdown)
7. [Integration Points](#7-integration-points)
8. [Reports & Documents](#8-reports--documents)
9. [Open Questions](#9-open-questions)
10. [Risks & Assumptions](#10-risks--assumptions)
11. [Implementation Phases](#11-implementation-phases)

---

## 1. Executive Summary

### 1.1 วัตถุประสงค์

พัฒนา Odoo 19 module สำหรับ **DP Survey & Law** เพื่อเป็น **Master Data** กลางของระบบจัดการยานพาหนะและอะไหล่ รองรับทั้ง 2 สาย:

1. **สายจัดหาอะไหล่ (Procure)** — จัดหาอะไหล่ผ่านเคลมประกัน (`itx_procure_vehicle_parts`)
2. **สายซื้อขายซากรถ (Revival)** — ซื้อซากรถ → ประเมิน → แยกชิ้นส่วน → ขาย (`itx_revival_vehicle`)

Module นี้ **ไม่มี flow ธุรกิจโดยตรง** แต่เป็น **foundation** ที่ทั้ง 2 สายอ้างอิง โดย:

1. **จัดเก็บ Vehicle Hierarchy** — Brand → Model → Generation → Spec (4 ระดับ)
2. **จัดเก็บ Part Master Data** — Part Categories, Part Templates, BOM Templates
3. **ขยาย product.template/product.product** — ให้รองรับ Vehicle Part mode + Product Variant (Origin × Condition)
4. **จัดเก็บ Lookup Tables** — Body Types, Engines, Part Origins, Part Conditions

### 1.2 ขอบเขต

| ขอบเขต | รายละเอียด |
|--------|-----------|
| **ประเภท** | Base Module / Master Data — **ไม่มี state machine หรือ business flow** |
| **Users** | Stock Manager (CRUD ทั้งหมด), Stock User (Read-only) |
| **Module** | `itx_info_vehicle` (depends: `base`, `product`, `stock`, `mrp`, `sale`, `purchase`, `stock_dropshipping`) |
| **Data** | Vehicle Spec ~13 records, Part Templates ~80 records, BOM Templates ~392 records (7 body types × 56 parts) |
| **Version** | 19.0.2.2.0 |
| **Status** | Production Ready — ใช้งานจริงร่วมกับ `itx_revival_vehicle` |

### 1.3 ความสำคัญ

- Module นี้เป็น **dependency หลัก** ของทั้ง `itx_procure_vehicle_parts` และ `itx_revival_vehicle`
- ถ้า Master Data ผิด → **ทั้ง 2 ระบบทำงานผิดหมด** (product ผิด, BOM ผิด, invoice ผิด)
- ต้องออกแบบ Vehicle Hierarchy ให้ **ถูกต้อง ครอบคลุม และขยายได้** ตั้งแต่ต้น

---

## 2. As-Is: กระบวนการปัจจุบัน

> **หมายเหตุ**: Module นี้เป็น Master Data — ไม่มี "business process" แบบ step-by-step
> As-Is ในที่นี้คือ **วิธีที่จัดเก็บข้อมูลรถยนต์และอะไหล่ก่อนมี Odoo**

### 2.1 การจัดเก็บข้อมูลรถยนต์

#### สาย Procure (จัดหาอะไหล่ประกัน)

| รายการ | รายละเอียด |
|--------|-----------|
| **Input** | ข้อมูลรถจากระบบ ePart/EMCS: ยี่ห้อ, รุ่น, ปี, VIN, ทะเบียน, สี, cc |
| **วิธีจัดเก็บ** | จดลง Excel/สมุดจดมือ, กรอกซ้ำใน ePart |
| **ปัญหา** | ❌ ข้อมูลรถเป็น free text — ไม่ normalized (TOYOTA vs Toyota vs โตโยต้า) |
| **ปัญหา** | ❌ ไม่มี mapping รถ → อะไหล่ที่ใช้ได้ |
| **ปัญหา** | ❌ ไม่มี historical data — ไม่รู้ว่าเคยจัดอะไหล่รถรุ่นนี้ราคาเท่าไร |

#### สาย Revival (ซื้อขายซากรถ)

| รายการ | รายละเอียด |
|--------|-----------|
| **Input** | รายการซากรถจากทิพยประกันภัย ทางอีเมล (สัปดาห์ละครั้ง, 15-20 คัน) |
| **ข้อมูลที่ได้** | ใบตรวจสอบซากรถ: ยี่ห้อ, รุ่น, ปี, VIN, ทะเบียน, สภาพ, ตำแหน่งเสียหาย, รูปถ่ายจากศูนย์/อู่ |
| **วิธีจัดเก็บ** | กระดาษ (ใบตรวจสอบ) + รูปถ่าย |
| **ปัญหา** | ❌ ข้อมูลรถเป็นกระดาษ — ค้นหาย้อนหลังไม่ได้ |
| **ปัญหา** | ❌ ไม่มีรายการชิ้นส่วนมาตรฐานตามประเภทตัวถัง (BOM Template) |
| **ปัญหา** | ❌ ไม่รู้ว่ารถรุ่นนี้ควรมีอะไหล่อะไรบ้าง — ต้องอาศัยความจำ/ประสบการณ์ |

### 2.2 การจัดเก็บข้อมูลอะไหล่

| รายการ | รายละเอียด |
|--------|-----------|
| **ชื่ออะไหล่** | Free text — เขียนต่างกันทุกครั้ง (กันชนหน้า vs กันชน(หน้า) vs bumper หน้า) |
| **ที่มา (Origin)** | ไม่ได้แยก OEM/Aftermarket ชัดเจน — ใช้คำว่า "แท้"/"เทียม" ในบทสนทนา LINE |
| **สภาพ (Condition)** | ไม่มี grading มาตรฐาน — ใช้คำว่า "ดี"/"พอใช้"/"ต้องซ่อม" แบบ subjective |
| **รหัสอะไหล่ (OEM Part No.)** | บางครั้งมี บางครั้งไม่มี — ไม่บังคับ |
| **ราคา** | ไม่มี benchmark — ราคาแต่ละร้านต่างกัน ไม่มี historical data |
| **ปัญหาหลัก** | ❌ **ไม่มี standard product catalog** — สร้างใหม่ทุกครั้ง ❌ **ไม่มี unique key** — ซ้ำกันได้ |

### 2.3 การ Map รถ → อะไหล่

| รายการ | รายละเอียด |
|--------|-----------|
| **วิธีปัจจุบัน** | อาศัยประสบการณ์ + ถามร้านอะไหล่ |
| **Cross-compatibility** | ไม่มีข้อมูลว่าอะไหล่รุ่นไหนใช้ร่วมกันได้ |
| **ปัญหา** | ❌ พนักงานใหม่ไม่รู้ว่ารถรุ่นนี้ใช้อะไหล่อะไร |
| **ปัญหา** | ❌ ไม่สามารถเสนออะไหล่ทดแทน (cross-compatible) ได้ |

### 2.4 Pain Points สรุป

| # | ปัญหา | ผลกระทบ | ความรุนแรง |
|---|-------|---------|-----------|
| P1 | ข้อมูลรถไม่ normalized (free text) | ค้นหาไม่เจอ, ซ้ำซ้อน | สูง |
| P2 | ไม่มี standard ชื่ออะไหล่ | เรียกต่างกันทุกครั้ง, สร้าง product ซ้ำ | สูง |
| P3 | ไม่มี BOM Template ตามประเภทตัวถัง | ไม่รู้ว่ารถรุ่นนี้ควรมีอะไหล่อะไร | สูง |
| P4 | ไม่มี unique key สำหรับอะไหล่ | product ซ้ำในระบบ | สูง |
| P5 | ไม่มี origin/condition มาตรฐาน | เปรียบเทียบราคาไม่ได้ | กลาง |
| P6 | ไม่มี cross-compatibility data | เสนอทดแทนไม่ได้ | กลาง |
| P7 | ไม่มี historical pricing | benchmark ราคาไม่ได้ | กลาง |
| P8 | ข้อมูลกระจาย (กระดาษ/LINE/Excel) | ค้นหาย้อนหลังไม่ได้ | สูง |

---

## 3. To-Be: ระบบใหม่

### 3.1 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         Odoo 19 — itx_info_vehicle                     │
│                                                                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    VEHICLE HIERARCHY (4 Levels)                    │  │
│  │                                                                    │  │
│  │  ┌─────────┐    ┌─────────┐    ┌──────────────┐    ┌───────────┐ │  │
│  │  │  Brand  │───►│  Model  │───►│  Generation  │───►│   Spec    │ │  │
│  │  │ (ยี่ห้อ) │ 1:N│  (รุ่น)  │ 1:N│    (เจน)     │ 1:N│  (สเปค)  │ │  │
│  │  │  4 rec  │    │  6 rec  │    │    5 rec     │    │  13 rec   │ │  │
│  │  └─────────┘    └─────────┘    └──────────────┘    └─────┬─────┘ │  │
│  │                                                          │       │  │
│  │  ┌──────────────────────┐   ┌──────────────────────┐     │       │  │
│  │  │  MGR Lookup Tables   │   │  Part Master Data     │     │       │  │
│  │  │  - Body Types (8)    │   │  - Part Categories    │     │       │  │
│  │  │  - Engines (10+)     │   │    (hierarchical)     │     │       │  │
│  │  └──────────┬───────────┘   │  - Part Templates     │     │       │  │
│  │             │               │    (~80 std names)     │     │       │  │
│  │             │               │  - BOM Templates       │     │       │  │
│  │             │               │    (~392 lines)        │     │       │  │
│  │             │               └──────────┬─────────────┘     │       │  │
│  │             │                          │                   │       │  │
│  └─────────────┼──────────────────────────┼───────────────────┼───────┘  │
│                │                          │                   │          │
│  ┌─────────────▼──────────────────────────▼───────────────────▼───────┐  │
│  │                    PRODUCT INTEGRATION                             │  │
│  │                                                                    │  │
│  │  product.template (inherit)                                       │  │
│  │  ├── itx_is_vehicle_part (Boolean)                                │  │
│  │  ├── itx_spec_id → Vehicle Spec                                   │  │
│  │  ├── itx_part_name_id → Part Template                             │  │
│  │  ├── itx_part_category_id → Part Category                        │  │
│  │  ├── itx_base_code (computed: BRAND-MODEL-GEN-SPEC-CAT-PART-SEQ) │  │
│  │  └── UK: (spec_id, part_name_id)                                  │  │
│  │                                                                    │  │
│  │  product.product (inherit)                                        │  │
│  │  └── default_code = base_code + Origin-abbr + Condition-abbr      │  │
│  │                                                                    │  │
│  │  Product Attributes (Dynamic Variants)                            │  │
│  │  ├── Part Origin: Genuine / OEM / Aftermarket                     │  │
│  │  └── Part Condition: Near New / Good / Fair / Poor                │  │
│  │                                                                    │  │
│  └────────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│  ┌─────────────────────────┐   ┌────────────────────────────────────┐   │
│  │    itx_revival_vehicle  │   │    itx_procure_vehicle_parts      │   │
│  │   (Salvage Processing)  │   │    (Insurance Parts Procurement)  │   │
│  │                         │   │                                    │   │
│  │  ใช้: Spec, Part Name,  │   │  ใช้: Spec (auto-create),         │   │
│  │  BOM Template, Origin,  │   │  Part Origin, Part Condition,     │   │
│  │  Condition, Category    │   │  Product Variant resolution       │   │
│  └─────────────────────────┘   └────────────────────────────────────┘   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Data Model — Vehicle Hierarchy

```
Brand → Model → Generation → Spec
  │       │         │           │
  │       │         │           ├── body_type_id → mgr.body.type
  │       │         │           ├── engine_id → mgr.engine
  │       │         │           ├── transmission (Selection)
  │       │         │           ├── drive_type (Selection)
  │       │         │           └── fuel_type (Selection)
  │       │         │
  │       │         ├── chassis_code (e.g., FD1/FD2)
  │       │         ├── year_start / year_end
  │       │         └── full_name (computed)
  │       │
  │       ├── abbr (e.g., CIV)
  │       └── full_name = "Honda Civic" (computed)
  │
  ├── abbr (e.g., HON)
  ├── country_id
  └── logo (Image)
```

### 3.3 Data Model — Part Master Data

```
Part Category (hierarchical, _parent_store)
  ├── เครื่องยนต์ (ENG)
  │   ├── หัวเครื่อง (HED)
  │   └── เสื้อสูบ (BLK)
  ├── ตัวถังภายนอก (EXT)
  │   ├── ไฟหน้า (FHL)
  │   └── กันชน (BMP)
  └── ...

Part Template (~80 standard part names)
  ├── ไฟหน้าซ้าย (HEADLIGHT_LH / HLT-L)
  ├── กันชนหน้า (BUMPER_FR / BMP-F)
  ├── เครื่องยนต์ทั้งลูก (ENGINE_ASSY / ENG-A)
  └── ...

BOM Template (per body type — e.g., Sedan ~56 parts)
  ├── body_type_id = Sedan
  │   ├── line 1: ไฟหน้าซ้าย × 1 (cost_weight: 2.5%)
  │   ├── line 2: ไฟหน้าขวา × 1 (cost_weight: 2.5%)
  │   ├── line 3: กันชนหน้า × 1 (cost_weight: 3.0%)
  │   └── ... (total cost_weight = 100%)
  └── ...
```

### 3.4 Product Variant Architecture (Origin × Condition)

```
product.template: "กันชนหน้า Civic FC"
  UK: (spec=Civic FC 1.5RS, part_name=กันชนหน้า)

  Attributes (Dynamic):
  ├── Part Origin: [Genuine, OEM, Aftermarket]
  └── Part Condition: [Near New, Good, Fair, Poor]

  Variants (สร้างเมื่อใช้จริง — dynamic):
  ├── product.product: กันชนหน้า (Genuine, Near New)
  │   └── default_code: HON-CIV-FC-1.5RS-EXT-BMPF-00001-GEN-NNW
  ├── product.product: กันชนหน้า (OEM, Good)
  │   └── default_code: HON-CIV-FC-1.5RS-EXT-BMPF-00001-OEM-GD
  └── ... (สร้างเพิ่มเมื่อมี stock จริง)
```

### 3.5 Internal Reference Format

```
BRAND - MODEL - GEN - SPEC - CAT - PART - SEQ - ORIGIN - CONDITION
  │       │      │      │      │     │     │       │         │
  ▼       ▼      ▼      ▼      ▼     ▼     ▼       ▼         ▼
 HON  -  CIV  - FD  - 1.8S - EXT - HLT - 00001 - GEN   -  NNW

Template level (itx_base_code):  HON-CIV-FD-1.8S-EXT-HLT-00001
Variant level (default_code):    HON-CIV-FD-1.8S-EXT-HLT-00001-GEN-NNW
```

### 3.6 Auto-Create Spec (จาก Procure Order)

```
Procure Order กรอก: ยี่ห้อ=TOYOTA, รุ่น=INNOVA, ปี=2015, VIN=MHFAA3EM...
    │
    ▼
กด [Create Spec]
    │
    ├── search หรือ create: Brand "TOYOTA"
    ├── search หรือ create: Model "INNOVA"
    ├── search หรือ create: Generation "2015" (year_start=2015)
    └── search หรือ create: Spec "INNOVA 2015" (source_module='procure')
    │
    ▼
vehicle_spec_id = ผูกกับ Procure Order
```

---

## 4. Feature Matrix

| # | Feature | As-Is | To-Be | Priority | Status |
|---|---------|-------|-------|----------|--------|
| **Vehicle Hierarchy** | | | | |
| F1 | Brand master data (ยี่ห้อ) | ❌ free text | ✅ Master table (code/name/abbr/logo/country) | สูง | Done |
| F2 | Model master data (รุ่น) | ❌ free text | ✅ Master table + full_name computed | สูง | Done |
| F3 | Generation (เจน/ช่วงปี) | ❌ ไม่มี | ✅ year_start/year_end + chassis_code | สูง | Done |
| F4 | Spec (สเปค — 4th level) | ❌ ไม่มี | ✅ body_type + engine + transmission + drive | สูง | Done |
| F5 | Related fields (Spec → Brand/Model/Gen) | ❌ N/A | ✅ auto-fill readonly | สูง | Done |
| F6 | Abbreviations (abbr) ทุก level | ❌ ไม่มี | ✅ auto-gen + editable (สำหรับ Internal Ref) | สูง | Done |
| F7 | Auto-create Spec จาก Procure | ❌ N/A | ✅ action_create_spec() + source_module flag | สูง | Done |
| **Lookup Tables** | | | | |
| F8 | Body Type master table | ❌ ไม่มี | ✅ 8+ types (Sedan/SUV/Double Cab/...) | สูง | Done |
| F9 | Engine master table | ❌ ไม่มี | ✅ code/name/displacement/fuel_type | สูง | Done |
| F10 | Fuel Type / Transmission / Drive Type | ❌ ไม่มี | ✅ Selection fields ใน Spec | กลาง | Done |
| **Part Master Data** | | | | |
| F11 | Part Category (hierarchical) | ❌ ไม่มี | ✅ _parent_store + complete_name | สูง | Done |
| F12 | Part Template (ชื่อมาตรฐาน ~80) | ❌ free text | ✅ Thai/English + abbr + default category | สูง | Done |
| F13 | BOM Template (per body type) | ❌ ไม่มี | ✅ ~392 lines + cost_weight (%) | สูง | Done |
| F14 | Part Origin master data | ❌ ไม่มี | ✅ Genuine/OEM/Aftermarket + attribute_value_id | สูง | Done |
| F15 | Part Condition master data | ❌ ไม่มี | ✅ Near New/Good/Fair/Poor + attribute_value_id | สูง | Done |
| F16 | Default stock location per part/category | ❌ ไม่มี | ✅ default_location_id chain | กลาง | Done |
| **Product Integration** | | | | |
| F17 | Vehicle Part mode (checkbox) | ❌ ไม่มี | ✅ itx_is_vehicle_part + conditional fields | สูง | Done |
| F18 | Auto-generate Internal Reference | ❌ ไม่มี | ✅ BRAND-MODEL-GEN-SPEC-CAT-PART-SEQ | สูง | Done |
| F19 | Unique constraint (spec + part_name) | ❌ ไม่มี | ✅ Python constraint + domain search | สูง | Done |
| F20 | Product Variants (Origin × Condition) | ❌ ไม่มี | ✅ Dynamic variant (create_variant='dynamic') | สูง | Done |
| F21 | _ensure_vehicle_part_attributes() | ❌ N/A | ✅ auto-attach Origin+Condition attribute lines | สูง | Done |
| F22 | _get_or_create_variant() | ❌ N/A | ✅ find/create dynamic variant by origin × condition | สูง | Done |
| F23 | product.product default_code compute | ❌ N/A | ✅ base_code + origin_abbr + condition_abbr | สูง | Done |
| F24 | Compatible Specs (Many2many) | ❌ ไม่มี | ✅ itx_compatible_spec_ids | ต่ำ | Done |
| **Data & Demo** | | | | |
| F25 | Seed data: Brands (4) | ❌ ไม่มี | ✅ Honda/Toyota/Isuzu/Nissan | สูง | Done |
| F26 | Seed data: Models (6) | ❌ ไม่มี | ✅ Civic/Accord/Vigo/Fortuner/D-Max/Almera | สูง | Done |
| F27 | Seed data: Generations (5) | ❌ ไม่มี | ✅ FD/FB/Vigo G2/Fortuner G2/D-Max G3 | สูง | Done |
| F28 | Seed data: Specs (13) | ❌ ไม่มี | ✅ Vigo 4 specs, Fortuner 2, Civic 3, D-Max 2 | สูง | Done |
| F29 | Seed data: Part Categories (20+) | ❌ ไม่มี | ✅ hierarchical tree | สูง | Done |
| F30 | Seed data: Part Templates (~80) | ❌ ไม่มี | ✅ from user Excel | สูง | Done |
| F31 | Seed data: BOM Templates (~392) | ❌ ไม่มี | ✅ 7 body types × ~56 parts | สูง | Done |
| F32 | Seed data: Product Attributes | ❌ ไม่มี | ✅ Origin (3 values) + Condition (4 values) | สูง | Done |
| F33 | Demo contacts (insurance/garages/dealers) | ❌ ไม่มี | ✅ 10+ demo contacts | กลาง | Done |
| **Menu & UI** | | | | |
| F34 | Dedicated App menu (Vehicle Parts >>) | ❌ ไม่มี | ✅ Application-level menu with icon | สูง | Done |
| F35 | Operations submenu (PO/SO/Transfers/MRP) | ❌ ไม่มี | ✅ Grouped operations shortcuts | กลาง | Done |
| F36 | Configuration submenu (Spec/Data/Templates) | ❌ ไม่มี | ✅ 4-level config menu | สูง | Done |
| **Security** | | | | |
| F37 | ACL: Stock User read-only | ❌ N/A | ✅ 12 models × 2 groups | สูง | Done |
| F38 | ACL: Stock Manager full CRUD | ❌ N/A | ✅ 12 models × 2 groups | สูง | Done |

---

## 5. Workflow Comparison

### 5.1 As-Is: ไม่มี Workflow (Master Data ไม่มี State Machine)

```
ข้อมูลรถ/อะไหล่: ไม่มีระบบ
    │
    ├── จดลง Excel
    ├── จดลงสมุด
    ├── กรอก ePart ใหม่ทุกครั้ง
    └── ส่ง LINE (free text)
```

### 5.2 To-Be: Master Data Lifecycle

```
                     ┌──────────────────────────────────────┐
                     │       MASTER DATA SETUP (one-time)    │
                     │                                      │
                     │  1. สร้าง Brand/Model/Gen/Spec       │
                     │  2. สร้าง Body Types + Engines       │
                     │  3. สร้าง Part Categories            │
                     │  4. สร้าง Part Templates (~80)       │
                     │  5. สร้าง BOM Templates (~392)       │
                     │  6. สร้าง Origin + Condition values   │
                     └──────────────┬───────────────────────┘
                                    │
                     ┌──────────────▼───────────────────────┐
                     │       DAILY USAGE (ongoing)           │
                     │                                      │
                     │  Revival Flow:                       │
                     │  ├── ประเมินซาก → เลือก Spec         │
                     │  ├── เลือก BOM Template → gen lines  │
                     │  ├── _get_or_create_variant()         │
                     │  └── product.product created          │
                     │                                      │
                     │  Procure Flow:                        │
                     │  ├── Procure Order กรอกข้อมูลรถ       │
                     │  ├── กด [Create Spec] → auto-create   │
                     │  ├── Vendor quote → resolve variant    │
                     │  └── product.product resolved          │
                     │                                      │
                     │  Growth:                              │
                     │  ├── เพิ่ม Brand/Model ตามที่พบ       │
                     │  ├── เพิ่ม Part Template ตามที่พบ     │
                     │  └── Spec เพิ่มอัตโนมัติจาก Procure   │
                     └──────────────────────────────────────┘
```

### 5.3 Product Creation Flow (Before vs After)

**Before (Prototype A — ไม่มี Variant):**
```
1 product.template = Spec + Part Name + Origin + Condition
UK: (spec, part_name, origin, condition) — 4 fields
product.product = 1:1 กับ template (ไม่มี variant)
```

**After (Current — Dynamic Variant):**
```
1 product.template = Spec + Part Name
UK: (spec, part_name) — 2 fields
product.product = variant จาก Origin × Condition (dynamic, สร้างเมื่อใช้จริง)
```

---

## 6. Module Breakdown

### 6.1 Module: `itx_info_vehicle` (Base Master Data)

| Component | Files | Description |
|-----------|-------|-------------|
| Vehicle Hierarchy | `vehicle_brand.py`, `vehicle_model.py`, `vehicle_generation.py`, `vehicle_spec.py` | 4-level hierarchy (Brand → Model → Generation → Spec) |
| Lookup Tables | `mgr_body_type.py`, `mgr_engine.py` | Body types (8+), Engines (10+) |
| Part Master Data | `part_category.py`, `template_part.py`, `template_bom.py` | Hierarchical categories, standard names (~80), BOM per body type (~392) |
| Origin & Condition | `part_origin.py`, `part_condition.py` | Master data + attribute_value_id mapping |
| Product Integration | `product_template.py`, `product_product.py` | Vehicle Part mode, base_code, variant default_code |
| Views | 12 XML files | Form/List/Search views for all models |
| Menu | `menuitems.xml` | App-level menu with Operations/Products/Configuration |
| Security | `ir.model.access.csv` | 12 models × 2 groups (User/Manager) |
| Data | 13 XML files | Sequences, master data, demo data |

### 6.2 Dependency Map

```
┌──────────────────────────────────────────────────────────────┐
│                    Odoo Core Modules                          │
│                                                              │
│  ┌──────┐ ┌─────────┐ ┌───────┐ ┌─────┐ ┌──────────┐       │
│  │ base │ │ product │ │ stock │ │ mrp │ │ sale     │       │
│  └──┬───┘ └────┬────┘ └───┬───┘ └──┬──┘ └─────┬────┘       │
│     │          │          │        │           │             │
│  ┌──┴──┐ ┌────┴────┐     │   ┌────┴────┐     │             │
│  │purch│ │dropship │     │   │         │     │             │
│  │ase  │ │ping     │     │   │         │     │             │
│  └──┬──┘ └────┬────┘     │   │         │     │             │
│     │         │          │   │         │     │             │
└─────┼─────────┼──────────┼───┼─────────┼─────┼─────────────┘
      │         │          │   │         │     │
      ▼         ▼          ▼   ▼         ▼     ▼
┌─────────────────────────────────────────────────────────────┐
│                   itx_info_vehicle                           │
│              (Master Data — Base Module)                     │
│                                                              │
│  Vehicle Hierarchy + Part Data + Product Integration        │
│  Version: 19.0.2.2.0                                        │
└─────────────────────┬────────────────────┬──────────────────┘
                      │                    │
         ┌────────────▼──────┐   ┌────────▼────────────────┐
         │ itx_revival_      │   │ itx_procure_vehicle_    │
         │   vehicle         │   │   parts                 │
         │                   │   │                         │
         │ Salvage→Assess→   │   │ ePart→RFQ→Quote→       │
         │ Dismantle→Stock   │   │ Select→Approve→Ship    │
         └───────────────────┘   └─────────────────────────┘
```

### 6.3 Technical Models (12 total)

| # | Model Name | Technical Name | Type | Records |
|---|-----------|----------------|------|---------|
| 1 | Brand | `itx.info.vehicle.brand` | Master | 4 |
| 2 | Model | `itx.info.vehicle.model` | Master | 6 |
| 3 | Generation | `itx.info.vehicle.generation` | Master | 5 |
| 4 | Spec | `itx.info.vehicle.spec` | Master | 13+ (grows) |
| 5 | Body Type | `itx.info.vehicle.mgr.body.type` | Lookup | 8 |
| 6 | Engine | `itx.info.vehicle.mgr.engine` | Lookup | 10+ |
| 7 | Part Category | `itx.info.vehicle.part.category` | Master | 20+ |
| 8 | Part Template | `itx.info.vehicle.template.part` | Master | ~80 |
| 9 | BOM Template | `itx.info.vehicle.template.bom` | Master | ~392 |
| 10 | Part Origin | `itx.info.vehicle.part.origin` | Lookup | 3 |
| 11 | Part Condition | `itx.info.vehicle.part.condition` | Lookup | 4 |
| 12 | Product Template | `product.template` (inherit) | Inherit | grows |
| 13 | Product Product | `product.product` (inherit) | Inherit | grows |

---

## 7. Integration Points

### 7.1 Odoo Module Integration

| # | Odoo Module | Integration | Direction | Details |
|---|------------|-------------|-----------|---------|
| I1 | `product` | inherit product.template + product.product | Extend | Vehicle Part fields, base_code compute, variant default_code |
| I2 | `stock` | stock.location reference | Read | default_location_id ใน Part Template/Category |
| I3 | `mrp` | mrp.bom ใช้ product.product (variant) | Read | BOM lines ผูก variant ที่ได้จาก _get_or_create_variant() |
| I4 | `sale` | sale.order line ใช้ product.product | Read | SO lines ผูก variant |
| I5 | `purchase` | purchase.order line ใช้ product.product | Read | PO lines ผูก variant |
| I6 | `stock_dropshipping` | dropship route ใช้ product.product | Read | Procure flow สร้าง SO → auto PO via dropship |
| I7 | `base` | res.country (Brand) + res.partner (contacts) | Read | Brand ผูกประเทศ |

### 7.2 Custom Module Integration

| # | Module | How it uses itx_info_vehicle | Key Methods |
|---|--------|------------------------------|-------------|
| M1 | `itx_revival_vehicle` | Assessment: เลือก Spec + BOM Template → generate lines | `_get_or_create_variant()`, `_ensure_vehicle_part_attributes()` |
| M2 | `itx_revival_vehicle` | Dismantling: สร้าง product variant เมื่อ actual ≠ assessed | `_get_or_create_variant()` |
| M3 | `itx_procure_vehicle_parts` | Procure Order: กรอกข้อมูลรถ → auto-create Spec | `action_create_spec()` on Procure Order |
| M4 | `itx_procure_vehicle_parts` | Approve: resolve variant จาก vendor quote origin × condition | `_get_or_create_variant()` |

### 7.3 External Systems (ไม่มี direct integration)

| # | System | Relation | Status |
|---|--------|----------|--------|
| E1 | ePart / EMCS | Vehicle info กรอกมือ → ใช้ข้อมูลเดียวกัน | Manual sync |
| E2 | EPC (Electronic Parts Catalog) | อนาคต — map Spec → EPC query → part list | Planned (Phase 3+) |
| E3 | LINE | ไม่เกี่ยวกับ master data | N/A |

---

## 8. Reports & Documents

### 8.1 Master Data Reports (Built-in via Odoo List/Export)

| # | Report | แหล่ง | รูปแบบ | ใช้โดย |
|---|--------|-------|--------|--------|
| R1 | Vehicle Spec List | Odoo List View + Export | Excel/PDF | Stock Manager — ตรวจสอบ/ส่ง user confirm |
| R2 | Part Template List | Odoo List View + Export | Excel/PDF | Stock Manager — review มาตรฐานชื่ออะไหล่ |
| R3 | BOM Template Matrix | Odoo List View (group by body_type) | Screen/Excel | Stock Manager — ตรวจ cost_weight 100% |
| R4 | Part Category Tree | Odoo List View (hierarchy) | Screen | Stock Manager — ตรวจโครงสร้างหมวดอะไหล่ |

### 8.2 Product Reports (ผ่าน Odoo standard)

| # | Report | แหล่ง | รูปแบบ | ใช้โดย |
|---|--------|-------|--------|--------|
| R5 | Vehicle Parts Catalog | Product List + filter itx_is_vehicle_part | Screen/Excel | DP Staff — ค้นหาอะไหล่ |
| R6 | Product Variants | Product Variant List + filter | Screen/Excel | DP Staff — ดู Origin × Condition ทั้งหมด |
| R7 | Inventory Valuation | Stock Valuation Report | Screen/PDF | บัญชี — ดูมูลค่าสต๊อก |

### 8.3 Cost Weight Report

| รายการ | รายละเอียด |
|--------|-----------|
| **วัตถุประสงค์** | ตรวจสอบว่า BOM Template แต่ละ body type มี cost_weight รวม = 100% |
| **แสดง** | body_type, total_weight, weight_status (✓ 100% / -2.00% / +1.50%) |
| **ใช้โดย** | Stock Manager ตอน setup + ตอน audit |
| **สร้างอัตโนมัติ** | computed field ใน BOM Template |

---

## 9. Open Questions

> คำถามที่ยังต้อง confirm กับ user/stakeholder ก่อนขยายระบบ

### 9.1 Vehicle Hierarchy (6 คำถาม)

| # | คำถาม | สมมติฐานปัจจุบัน | ผลกระทบถ้าสมมติฐานผิด |
|---|-------|-----------------|---------------------|
| Q1 | Spec ที่ auto-create จาก Procure Order ต้องมี body_type/engine ไหม? | ไม่ต้อง — Procure กรอกแค่ ยี่ห้อ/รุ่น/ปี/VIN | ถ้าต้อง → user ต้องกรอกเพิ่ม → UX ช้าลง |
| Q2 | รถยี่ห้อนอกเหนือจาก Honda/Toyota/Isuzu/Nissan ที่ต้องรองรับมีอะไรบ้าง? | เพิ่มได้ตลอด (master data) | ถ้ามีรถยุโรป → อาจต้องเพิ่ม body type/engine ใหม่ |
| Q3 | Generation ที่มี Facelift (Minor Change) ต้องแยก record หรือใช้ record เดียว? | แยก record (Pre-MC / Post-MC) | ถ้าใช้ record เดียว → อาจมีอะไหล่ที่ไม่เข้ากันปนกัน |
| Q4 | ข้อมูล Spec ที่มีอยู่ (13 records) ครบถ้วนพอสำหรับ Phase 1 หรือไม่? | ครบ — เพิ่มเรื่อยๆ ตามที่เจอ | ถ้าไม่ครบ → Revival assessment หา Spec ไม่เจอ |
| Q5 | รถ EV / PHEV มีอะไหล่ที่ต่างจากรถน้ำมันมากน้อยแค่ไหน? | BOM Template แยก body_type ได้ | ถ้าต่างมาก → อาจต้องเพิ่ม Part Template + BOM เฉพาะ EV |
| Q6 | รถ 6 ล้อ / 10 ล้อ / หัวลาก มีแผนจะเพิ่มเมื่อไร? | รองรับแล้ว (body type + drivetrain) แต่ยังไม่มี data | ถ้าเร็ว → ต้องสร้าง BOM Template สำหรับ truck body types |

### 9.2 Part Master Data (6 คำถาม)

| # | คำถาม | สมมติฐานปัจจุบัน | ผลกระทบถ้าสมมติฐานผิด |
|---|-------|-----------------|---------------------|
| Q7 | Part Template ~80 ชิ้นครบถ้วนหรือยัง? | ครบสำหรับ Phase 1 — ตาม Excel จาก user | ถ้าไม่ครบ → Revival assessment ไม่มีชื่ออะไหล่ให้เลือก |
| Q8 | BOM Template ต้อง 100% cost_weight เป๊ะทุก body type หรือไม่? | ควร 100% แต่ไม่ enforce (show warning) | ถ้าไม่ 100% → cost allocation คลาดเคลื่อน → standard price ผิด |
| Q9 | Part Category hierarchy ลึกสุดกี่ level? | 2-3 levels (เช่น เครื่องยนต์ / หัวเครื่อง / ฝาสูบ) | ถ้าลึกกว่า → complete_name ยาวเกิน → UI ไม่สวย |
| Q10 | Origin values: "Genuine" ต่างจาก "OEM" อย่างไร? | Genuine = ของแท้จากศูนย์, OEM = ของแท้จากผู้ผลิตอะไหล่ | ถ้า user ใช้คำต่าง → ต้องอธิบาย/training |
| Q11 | Condition "Poor" ต้องเก็บไหม? หรือแค่ 3 ระดับพอ? | 4 ระดับ (Near New / Good / Fair / Poor) | ถ้า 3 ระดับพอ → ลด variant combinations |
| Q12 | Part Template ต้องมีรูปภาพไหม? | ไม่มี (Phase 1) | ถ้าต้อง → เพิ่ม Image field + upload process |

### 9.3 Product Variant (5 คำถาม)

| # | คำถาม | สมมติฐานปัจจุบัน | ผลกระทบถ้าสมมติฐานผิด |
|---|-------|-----------------|---------------------|
| Q13 | Dynamic variant เป็นวิธีที่ถูกต้องหรือไม่? (vs. always create all) | Dynamic — สร้างเมื่อใช้จริง | ถ้าต้อง always → 3×4=12 variants ต่อ template → product explosion |
| Q14 | Internal Reference (default_code) format ยาวเกินไปไหม? | 9 segments (ยาว ~30 chars) | ถ้ายาวเกิน → พิมพ์บาร์โค้ดไม่ได้ → ต้อง shorten |
| Q15 | Odoo standard product search หา vehicle parts ได้ดีพอหรือไม่? | ดีพอ — filter by spec/brand/category | ถ้าไม่พอ → อาจต้องสร้าง custom search view |
| Q16 | product.template per (spec + part_name) ถูกต้องหรือไม่? (vs. per part_name across specs) | ถูกต้อง — แยก template ตาม spec | ถ้ารวม → variant explosion (spec × origin × condition) |
| Q17 | EPC integration ในอนาคตต้องเปลี่ยน data model หรือไม่? | ไม่ต้อง — แค่เพิ่ม mapping fields | ถ้าต้อง → schema migration ยาก |

### 9.4 BOM Template & Cost (4 คำถาม)

| # | คำถาม | สมมติฐานปัจจุบัน | ผลกระทบถ้าสมมติฐานผิด |
|---|-------|-----------------|---------------------|
| Q18 | cost_weight % ใครเป็นคนกำหนด? | Stock Manager กำหนดตาม market value | ถ้าไม่มี benchmark → cost allocation ไม่แม่น |
| Q19 | BOM Template ต้องแยก pre-MC / post-MC ไหม? | ใช้ body type เดียว — minor change ไม่กระทบ part list | ถ้ากระทบ → ต้องสร้าง BOM Template ซ้ำ |
| Q20 | default_part_origin/condition ใน BOM Template ใช้ค่าอะไร? | OEM + Good (default สำหรับซาก) | ถ้าต่าง → ต้องแก้ BOM Template data |
| Q21 | รถ 1 คัน มี Spec เดียว แต่มี body type เดียว — BOM Template per body type ถูกหรือไม่? | ถูก — body type กำหนด part list | ถ้ารถ 1 คันมีหลาย body (เช่น Civic sedan/hatch) → Spec level ถูกอยู่แล้ว |

### 9.5 Naming & Localization (4 คำถาม)

| # | คำถาม | สมมติฐานปัจจุบัน | ผลกระทบถ้าสมมติฐานผิด |
|---|-------|-----------------|---------------------|
| Q22 | ชื่ออะไหล่ใช้ภาษาไทยหรืออังกฤษเป็นหลัก? | ไทย (name) + อังกฤษ (name_en) | ถ้าใช้อังกฤษเป็นหลัก → ต้อง swap |
| Q23 | Abbreviation (abbr) ควรเป็น 3 หรือ 4 หรือ 10 ตัวอักษร? | max 10 แต่ส่วนใหญ่ 3-4 | ถ้ายาวกว่า → internal ref ยาวเกิน |
| Q24 | ePart/EMCS ใช้ชื่อรถ format ไหน? (TOYOTA vs Toyota vs โตโยต้า) | TOYOTA (uppercase) — ตรง brand.code | ถ้าต่าง → auto-create Spec อาจ match ไม่เจอ |
| Q25 | Procure flow ใช้ free text part name แต่ Revival ใช้ Part Template — ต้อง merge ไหม? | ไม่ merge — Procure ยังใช้ free text (ข้อมูลจาก ePart) | ถ้า merge → ต้อง map free text → Part Template (ยาก) |

### 9.6 Security & Access (3 คำถาม)

| # | คำถาม | สมมติฐานปัจจุบัน | ผลกระทบถ้าสมมติฐานผิด |
|---|-------|-----------------|---------------------|
| Q26 | Stock Manager group เพียงพอหรือต้องสร้าง Vehicle Manager group แยก? | Stock Manager เพียงพอ | ถ้าต้องแยก → สร้าง group ใหม่ + ACL ใหม่ |
| Q27 | Master data ต้องมี audit log (chatter) ไหม? | ไม่มี (ใช้ git log แทน) | ถ้าต้อง → เพิ่ม _inherit = ['mail.thread'] |
| Q28 | Portal users ต้องดู master data ได้ไหม? | ไม่ต้อง — portal ใช้ผ่าน Procure/Revival flow | ถ้าต้อง → เพิ่ม ACL สำหรับ portal group |

### 9.7 Data Quality (4 คำถาม)

| # | คำถาม | สมมติฐานปัจจุบัน | ผลกระทบถ้าสมมติฐานผิด |
|---|-------|-----------------|---------------------|
| Q29 | ข้อมูล vehicle spec ที่ seed มาถูกต้องหรือไม่? (body type, engine mapping) | ถูกต้องตาม best guess — demo_specs_from_excel.xml | ถ้าผิด → Revival generate BOM ผิด |
| Q30 | Engine displacement ใน Spec ต้องเป๊ะ (เช่น 2.494 vs 2.5)? | ปัดเลข (2.5, 3.0) | ถ้าต้องเป๊ะ → เปลี่ยน digits precision |
| Q31 | Part Template ที่ import จาก Excel ต้อง review กับ user ก่อน go-live หรือไม่? | ต้อง review — อาจมีชื่อเรียกต่างจาก user | ถ้าไม่ review → user หาอะไหล่ไม่เจอ |
| Q32 | Brand abbreviation (HON, TOY, ISZ) ต้องตรงกับมาตรฐานอุตสาหกรรมไหม? | ไม่ต้อง — ใช้ภายในบริษัท | ถ้าต้อง → ตรวจสอบกับ EPC standard codes |

### 9.8 Migration & Scale (3 คำถาม)

| # | คำถาม | สมมติฐานปัจจุบัน | ผลกระทบถ้าสมมติฐานผิด |
|---|-------|-----------------|---------------------|
| Q33 | ระบบต้องรองรับรถกี่ยี่ห้อ/รุ่นในอนาคต? | 10-20 ยี่ห้อ, 50-100 รุ่น | ถ้ามากกว่า → UI อาจช้า → ต้องทำ lazy loading |
| Q34 | Part Template ที่เพิ่มในอนาคตต้องมี approval flow ไหม? | ไม่ต้อง — Stock Manager สร้างได้เลย | ถ้าต้อง → เพิ่ม state machine ใน Part Template |
| Q35 | ถ้าเปลี่ยนชื่อ Variant → Spec แล้ว ต้อง migrate database เก่าหรือไม่? | ไม่ — ใช้ database ใหม่ | ถ้าต้อง migrate → เขียน migration script |

---

## 10. Risks & Assumptions

### 10.1 Assumptions (สมมติฐาน)

| # | สมมติฐาน | ถ้าผิด → ผลกระทบ |
|---|---------|------------------|
| A1 | Vehicle hierarchy 4 ระดับ (Brand → Model → Gen → Spec) เพียงพอ | ถ้าต้อง 5 ระดับ (เช่น Platform) → refactor ทั้ง module |
| A2 | Body type กำหนด part list (BOM Template) ได้ | ถ้า part list ต้องแยกตาม spec → BOM Template per spec (data explosion) |
| A3 | Dynamic variant (Origin × Condition) เหมาะกว่า always-create | ถ้าต้อง always-create → 12 variants ต่อ template ทุกครั้ง |
| A4 | Part Origin 3 ค่า + Part Condition 4 ค่า เพียงพอ | ถ้าเพิ่ม → ต้องแก้ attribute values + อาจกระทบ variant ที่มี |
| A5 | Procure flow ใช้ free text part name (ไม่ผ่าน Part Template) | ถ้าต้อง map → ต้องสร้าง fuzzy matching logic |
| A6 | Stock User read-only / Stock Manager full CRUD เพียงพอ | ถ้าต้องแยก group → สร้าง security group ใหม่ |
| A7 | ข้อมูล seed (13 specs, 80 part templates, 392 BOM lines) ถูกต้อง | ถ้าผิด → Revival/Procure ทำงานผิด |
| A8 | Rename Variant → Spec ไม่ต้อง migrate database เก่า | ถ้าต้อง migrate → เขียน rename migration script |

### 10.2 Risks (ความเสี่ยง)

| # | ความเสี่ยง | ผลกระทบ | โอกาส | การป้องกัน |
|---|-----------|---------|-------|-----------|
| R1 | Master data ผิด → ทั้ง 2 module ทำงานผิด | **สูงมาก** — BOM ผิด, product ผิด, invoice ผิด | ต่ำ (review แล้ว) | User review + validation constraints |
| R2 | Part Template ชื่อไม่ตรง user expectation | กลาง — หาอะไหล่ไม่เจอ | กลาง | User review ก่อน go-live |
| R3 | BOM Template cost_weight ไม่รวม 100% | กลาง — cost allocation คลาดเคลื่อน | กลาง | computed weight_status warning |
| R4 | Dynamic variant สร้าง product explosion ถ้า Origin/Condition เพิ่ม | กลาง — performance ลดลง | ต่ำ | จำกัด attribute values (3×4=12 max) |
| R5 | Auto-create Spec จาก Procure สร้าง duplicate (ชื่อต่างเล็กน้อย) | กลาง — master data สกปรก | กลาง | normalize ก่อน search + duplicate warning |
| R6 | EPC integration อนาคตอาจต้อง refactor data model | กลาง — เสียเวลา rework | ต่ำ | เตรียม code/abbr fields ไว้แล้ว (EPC-Ready) |
| R7 | Internal Reference ยาวเกินไป (9 segments) | ต่ำ — barcode/label ไม่พอ | กลาง | ปรับ abbr ให้สั้นลง / ใช้ QR code |
| R8 | Performance ลดลงเมื่อ product เยอะ (1000+ templates) | กลาง — search ช้า | ต่ำ (indexed) | index ทุก field ที่ search + stored computed |

---

## 11. Implementation Phases

### Phase 1: Core Master Data (COMPLETED)

| # | งาน | Status | หมายเหตุ |
|---|-----|--------|---------|
| 1.1 | Vehicle Hierarchy (Brand/Model/Gen/Spec) | ✅ Done | 4-level hierarchy + related fields |
| 1.2 | Lookup Tables (Body Type, Engine) | ✅ Done | mgr namespace + master data |
| 1.3 | Part Category (hierarchical) | ✅ Done | _parent_store + complete_name |
| 1.4 | Part Template (~80 std names) | ✅ Done | Thai/English + abbr + category |
| 1.5 | Product Template inherit (Vehicle Part mode) | ✅ Done | itx_is_vehicle_part + base_code |
| 1.6 | Security ACL (User/Manager) | ✅ Done | 12 models × 2 groups |
| 1.7 | Menu structure (App-level) | ✅ Done | Vehicle Parts >> with submenus |
| 1.8 | Seed data (brands/models/specs) | ✅ Done | XML data files |

### Phase 2: Product Variant + BOM Template (COMPLETED)

| # | งาน | Status | หมายเหตุ |
|---|-----|--------|---------|
| 2.1 | Part Origin master data + attribute_value mapping | ✅ Done | Genuine/OEM/Aftermarket |
| 2.2 | Part Condition master data + attribute_value mapping | ✅ Done | Near New/Good/Fair/Poor |
| 2.3 | Product Attributes (dynamic variant) | ✅ Done | product_attribute_data.xml |
| 2.4 | _ensure_vehicle_part_attributes() | ✅ Done | auto-attach attribute lines |
| 2.5 | _get_or_create_variant() | ✅ Done | find/create dynamic variant |
| 2.6 | product.product default_code compute | ✅ Done | base_code + origin + condition |
| 2.7 | Unique constraint (spec + part_name) | ✅ Done | Python constraint |
| 2.8 | BOM Template model + data (~392 lines) | ✅ Done | per body type + cost_weight |
| 2.9 | BOM Template cost_weight validation | ✅ Done | computed total + status |
| 2.10 | Part Template default_location_id | ✅ Done | stock location chain |

### Phase 3: Auto-Create Spec + Menu Revamp (COMPLETED)

| # | งาน | Status | หมายเหตุ |
|---|-----|--------|---------|
| 3.1 | Spec source_module field (revival/procure) | ✅ Done | track origin |
| 3.2 | App-level menu (Vehicle Parts >>) | ✅ Done | Operations/Products/Config |
| 3.3 | Operations shortcut menus (PO/SO/Transfers/MRP) | ✅ Done | Quick access |
| 3.4 | Demo contacts data (insurance/garages/dealers) | ✅ Done | 10+ contacts |

### Phase 4: Enhancements (PLANNED — ยังไม่เริ่ม)

| # | งาน | Status | Priority |
|---|-----|--------|----------|
| 4.1 | Cross-compatibility matrix (Spec-to-Spec) | ⬜ Planned | ต่ำ |
| 4.2 | Smart search: พิมพ์ "Civic FD 1.8" → หา Spec | ⬜ Planned | กลาง |
| 4.3 | Image gallery สำหรับ Part Template | ⬜ Planned | ต่ำ |
| 4.4 | Import/Export vehicle data (CSV/Excel) | ⬜ Planned | กลาง |
| 4.5 | EPC integration mapping fields | ⬜ Planned | ต่ำ |
| 4.6 | Year filter ในการค้นหา Spec | ⬜ Planned | กลาง |
| 4.7 | Audit log (chatter) สำหรับ master data | ⬜ Planned | ต่ำ |
| 4.8 | Dashboard: data coverage overview | ⬜ Planned | ต่ำ |

---

## Appendix A: Design Decisions Log

| # | Decision | Why | Date |
|---|----------|-----|------|
| D1 | Variant → Spec (rename) | "Variant" สับสนกับ Odoo Product Variants | 2026-03-30 |
| D2 | Body Type อยู่ใน Spec (ไม่ใช่ Model/Generation) | 1 Spec = 1 Body Type ชัดเจน (e.g., Civic Hatch ≠ Civic Sedan) | 2026-03-30 |
| D3 | Engine เป็น lookup table (`mgr.engine`) | ป้องกัน typo (2L vs 2l vs 2 L) | 2026-03-30 |
| D4 | Namespace `mgr` แทน `adm` | mgr = business master data, adm = IT config | 2026-03-30 |
| D5 | Origin/Condition ใช้ dynamic variant (ไม่ใช่ always-create) | ไม่ต้องการ empty variants — สร้างเมื่อมีของจริง | 2026-04 |
| D6 | เก็บ Part Origin/Condition model + attribute_value mapping | เก็บ code/abbr ไว้ใช้ใน default_code + trace กลับ master ได้ | 2026-04 |
| D7 | 1 template = spec + part_name (ไม่ใช่ part_name across specs) | ต่าง spec ราคาต่างกันมาก — ไม่เหมาะเป็น variant | 2026-04 |
| D8 | Year ไม่อยู่ใน Spec | Spec = master data (ประเภท), ปีเฉพาะคัน → Salvage Car (Phase 2) | 2026-03-30 |
| D9 | Unique key: (spec, part_name) on product.template | OEM Part Number optional — เติมทีหลังได้ | 2026-03-30 |
| D10 | รองรับรถ 6-10 ล้อ/หัวลาก แต่ยังไม่มี data | เตรียม body type + drivetrain values ไว้ | 2026-03-30 |

---

*Document Version: 1.0*
*Created: 2026-04-19*
*Authors: Chainaris Padungkul + Claude AI*
