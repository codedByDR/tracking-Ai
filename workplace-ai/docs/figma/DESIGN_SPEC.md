# WorkplaceAI — Figma Design Specification

> **Version:** 1.0 | **Design Tool:** Figma | **Last Updated:** March 2026

---

## Design System

### Color Palette

| Token | Hex | Usage |
|---|---|---|
| `primary-600` | `#2563EB` | Primary buttons, active nav, links |
| `primary-50` | `#EFF6FF` | Hover backgrounds, card accents |
| `indigo-600` | `#4F46E5` | AI assistant elements |
| `green-600` | `#16A34A` | Success states, approve actions |
| `red-600` | `#DC2626` | Error states, reject actions |
| `yellow-500` | `#EAB308` | Warning, pending status |
| `gray-800` | `#1F2937` | Primary text |
| `gray-500` | `#6B7280` | Secondary text |
| `gray-100` | `#F3F4F6` | Page background |
| `white` | `#FFFFFF` | Card backgrounds |

### Typography

| Style | Font | Weight | Size | Line Height |
|---|---|---|---|---|
| Heading 1 | Inter | 700 | 28px | 36px |
| Heading 2 | Inter | 600 | 22px | 30px |
| Heading 3 | Inter | 600 | 18px | 26px |
| Body | Inter | 400 | 14px | 22px |
| Body Small | Inter | 400 | 12px | 18px |
| Label | Inter | 500 | 12px | 16px |
| Button | Inter | 600 | 14px | 20px |

### Spacing Scale

`4px · 8px · 12px · 16px · 20px · 24px · 32px · 40px · 48px · 64px`

### Border Radius

| Token | Value | Usage |
|---|---|---|
| `rounded-sm` | 4px | Badges, chips |
| `rounded-lg` | 8px | Buttons, inputs |
| `rounded-xl` | 12px | Cards |
| `rounded-2xl` | 16px | Hero cards, modals |
| `rounded-full` | 9999px | Avatars, status dots |

### Shadows

| Token | Value |
|---|---|
| `shadow-sm` | `0 1px 3px rgba(0,0,0,0.08)` |
| `shadow-md` | `0 4px 12px rgba(0,0,0,0.10)` |
| `shadow-lg` | `0 8px 24px rgba(0,0,0,0.12)` |

---

## Component Library

### Buttons

| Variant | Background | Text | Border | Usage |
|---|---|---|---|---|
| Primary | `primary-600` | White | None | Main CTAs |
| Secondary | White | `primary-600` | `primary-200` | Secondary actions |
| Danger | `red-600` | White | None | Reject, delete |
| Ghost | Transparent | `gray-600` | None | Tertiary actions |

**States:** Default → Hover (10% darker) → Active (20% darker) → Disabled (40% opacity)

### Status Badges

| Status | Background | Text Color |
|---|---|---|
| Pending | `yellow-100` | `yellow-800` |
| In Review | `blue-100` | `blue-800` |
| Approved | `green-100` | `green-800` |
| Rejected | `red-100` | `red-800` |
| Completed | `gray-100` | `gray-700` |
| Cancelled | `gray-100` | `gray-500` |

### Priority Badges

| Priority | Background | Text Color |
|---|---|---|
| Urgent | `red-100` | `red-700` |
| Standard | `blue-100` | `blue-700` |
| Low | `gray-100` | `gray-600` |

### Cards

- **Default Card:** White background, `shadow-sm`, `rounded-xl`, 20px padding
- **Hover Card:** `shadow-md` on hover, `border-primary-300` on hover
- **Accent Card (left border):** 4px left border in category color
- **Hero Card:** Gradient background (`primary-600` → `indigo-600`), white text

### Form Inputs

- **Text Input:** White bg, `gray-300` border, `rounded-lg`, 12px padding, `primary-600` focus ring
- **Textarea:** Same as input, min-height 96px
- **Select:** Same as input with chevron icon
- **File Upload:** Dashed border, `gray-200`, drag-and-drop zone

### Navigation Bar

- Height: 64px
- Background: White
- Shadow: `shadow-sm`
- Logo: 28px icon + 20px bold text
- Nav links: 14px medium, active state with `primary-50` background
- Right: notification bell + user avatar

---

## Screen Designs

### 1. Employee Dashboard (`/dashboard`)

**Layout:** Full-width, max-width 1152px, centered, 32px horizontal padding

**Sections (top to bottom):**
1. **Welcome Hero Card** — gradient blue, greeting + CTA button + AI avatar icon
2. **KPI Row** — 4 metric cards (Total, Pending, Completed, Rejected)
3. **Quick Actions** — 5 category shortcut cards in a horizontal scroll row
4. **AI Assistant Bubble** — indigo card with avatar, proactive message, "Ask AI" button
5. **Request List** — card list with status/priority badges, SLA column, click-to-detail

**Responsive breakpoints:**
- Desktop (≥1280px): 4-column KPI row, 5-column quick actions
- Tablet (768–1279px): 2-column KPI row, 3-column quick actions
- Mobile (<768px): 1-column, stacked layout

---

### 2. Submit Request Wizard (`/submit`)

**Layout:** Centered, max-width 768px, 3-step wizard

**Step 1 — Category Selection:**
- Step indicator (3 steps) at top
- 5 category cards in a vertical list
- Each card: icon (48px, blue-50 bg) + title + description + chevron
- Hover: blue border + shadow

**Step 2 — Request Details:**
- Title input (full width)
- Description textarea (4 rows)
- Priority selector (dropdown)
- "AI Triage" button (indigo, with sparkle icon)
- File upload zone
- Back + "Review Request" navigation

**Step 3 — Review & Submit:**
- Summary table (label + value rows)
- Back + "Submit Request" (green) navigation

---

### 3. Manager Dashboard (`/manager`)

**Layout:** Full-width, max-width 1152px

**Sections:**
1. **Header** — title + "Manage Delegations" button
2. **KPI Row** — Pending, Approved Today, Rejected Today, SLA Breached
3. **Approval Queue** — cards with left accent border (color = priority)
   - Each card: title + priority badge + requester info + description + Approve/Reject/Request Info buttons
   - Reject opens a modal with reason textarea

**Delegation Modal:**
- Delegate name/email input
- Date range picker (From / Until)
- Reason textarea
- Cancel + Create Delegation buttons

---

### 4. Admin Analytics Dashboard (`/admin`)

**Layout:** Full-width, max-width 1344px

**Sections:**
1. **Header** — title + date range filter + Export button
2. **KPI Row** — 5 metric cards with top border accent
3. **Charts Row** — 2 cards side by side:
   - Left: Requests by Category (horizontal bar chart)
   - Right: SLA Compliance by Department (progress bars)
4. **Recent Requests Table** — sortable, paginated

---

## AI Avatar Design

- **Shape:** Circular, 40–80px depending on context
- **Color:** Indigo gradient (`#4F46E5` → `#7C3AED`)
- **Icon:** `smart_toy` (Material Icons) in white
- **Animation:** Subtle pulse on "thinking" state
- **Personality:** Friendly, professional, gender-neutral

---

## Figma File Structure

```
WorkplaceAI Design
├── 🎨 Design System
│   ├── Colors
│   ├── Typography
│   ├── Spacing & Grid
│   └── Components
│       ├── Buttons
│       ├── Badges
│       ├── Cards
│       ├── Forms
│       ├── Navigation
│       └── AI Avatar
├── 📱 Mobile Screens
│   ├── Dashboard
│   ├── Submit Request
│   ├── Request Detail
│   └── Notifications
├── 🖥️ Desktop Screens
│   ├── Employee Dashboard
│   ├── Submit Request Wizard
│   ├── Request Detail
│   ├── Manager Dashboard
│   └── Admin Analytics
└── 🔄 Flows & Prototypes
    ├── Employee Request Flow
    ├── Manager Approval Flow
    └── Admin Report Flow
```

---

## Accessibility Guidelines

- **Contrast ratio:** Minimum 4.5:1 for body text, 3:1 for large text (WCAG AA)
- **Focus indicators:** 2px `primary-600` outline on all interactive elements
- **Touch targets:** Minimum 44×44px on mobile
- **Screen reader:** All icons have `aria-label`, all form fields have `<label>`
- **Color independence:** Status never conveyed by color alone (always includes text label)

---

*Design Spec Version: 1.0 | Last Updated: March 2026*
