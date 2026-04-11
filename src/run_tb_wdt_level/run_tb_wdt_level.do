# Clean

vlib work

# Compile
vlog ../WDT32_core.v
vlog tb_wdt_level_bug.v

# Simulate
vsim -voptargs=+acc work.tb_wdt_level_bug

# Waveform
add wave -r *

# Highlight signals quan trọng
add wave sim:/tb_wdt_level_bug/dut/WDTMR
add wave sim:/tb_wdt_level_bug/tick
add wave sim:/tb_wdt_level_bug/WDTTO

# Run
run -all

wave zoom full