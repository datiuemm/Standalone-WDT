<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

This design implements a configurable 32-bit Watchdog Timer (WDT) with optional password protection.

The WDT is a 32-bit down-counter. It loads a predefined value (WDTLOAD) and decrements on each tick.
If the counter reaches zero without being fed, a timeout event (OE) is generated.

---

## Input Description

### ui[0] — WDTEN (Enable)
- 0: Watchdog disabled → counter continuously reloads
- 1: Watchdog enabled → counter starts counting down

---

### ui[2:1] — PWD_SEL (Password Mode)
Selects access control behavior:

- 00: No password required  
- 01: Fixed password required 
- 10: No password required (same as 00)  
- 11: Dynamic password (Fibonacci sequence)

---

### ui[5:3] — TIME_SEL (Timeout Selection)
Selects timeout duration:

| TIME_SEL | Timeout |
|---------|--------|
| 000 | WDTLOAD = tick_per_sec / 10 |
| 001 | WDTLOAD = tick_per_sec |
| 010 | WDTLOAD = tick_per_sec × 10 |
| 011 | WDTLOAD = tick_per_sec × 100 |
| others | default = tick_per_sec |

---

### ui[7:6] — DIV (Clock Divider Selection)
Controls tick generation speed:

| DIV | tick_per_sec |
|-----|-------------|
| 00 | 32,000,000 |
| 01 | 16,000,000 |
| 10 | 8,000,000 |
| 11 | 1,000,000 |

---

### uio[0] — FEED
- 1: Attempt to reload watchdog counter
- 0: No action

---

### uio[7:1] — PWD[6:0] (Password Input)
Password used when password mode is enabled.

---

## Password Mechanism

### Fixed Password (PWD_SEL = 01)
- Default password: 1010_110
- Fibonacci sequence password: Start with 0 and 1, if last password is 89, it will return 1

## How to test

The design is verified using Cocotb simulation.

### Test steps

1. **Reset**
   - Apply rst_n = 0, then release to 1

2. **Enable WDT**
   - Set ui[0] = 1
   - Verify WDTEN output is asserted

3. **Access Control**
   - Select password mode (PWD_SEL)
   - Provide incorrect password
   - Verify AE = 1

4. **Timeout Test**
   - Configure DIV and TIME_SEL
   - Do not feed watchdog
   - Wait until OE = 1

5. **Feed Test**
   - Provide FEED signal with correct password
   - Verify counter reload (no timeout)

## External hardware

All built-in, we are all in-house, no need to outsource, because we are strong enough
