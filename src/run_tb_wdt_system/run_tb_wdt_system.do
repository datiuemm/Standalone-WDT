# ================= CLEAN =================
if {[file exists work]} {
    vdel -all
}
vlib work

# ================= COMPILE =================
vlog ../clk_div.v
vlog ../WDT32_core.v
vlog tb_wdt_system.v

# ================= SIM =================
vsim -voptargs=+acc work.tb_wdt_system

# ================= WAVE =================
# add toàn bộ signal
add wave -r sim:/tb_wdt_system/*

# add riêng các signal quan trọng
add wave sim:/tb_wdt_system/clk
add wave sim:/tb_wdt_system/rst_n
add wave sim:/tb_wdt_system/div
add wave sim:/tb_wdt_system/tick
add wave sim:/tb_wdt_system/WDTTO
add wave sim:/tb_wdt_system/u_wdt/WDTMR

# ================= LOG =================
log -r sim:/tb_wdt_system/*

# ================= RUN =================
run -all

wave zoom full