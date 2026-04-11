# Clean
vlib work

# Compile
vlog ../WDT32_core.v
vlog tb_wdt_pulse_ok.v

# Simulate
vsim -voptargs=+acc work.tb_wdt_pulse_ok

# Waveform
add wave -r *

# Signal quan trọng
add wave sim:/tb_wdt_pulse_ok/dut/WDTMR
add wave sim:/tb_wdt_pulse_ok/tick
add wave sim:/tb_wdt_pulse_ok/WDTTO

# Run
run -all

wave zoom full