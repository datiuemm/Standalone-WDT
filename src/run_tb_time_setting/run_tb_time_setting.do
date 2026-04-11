# Clean

vlib work

# Compile
vlog ../time_setting.v
vlog tb_time_setting.v

# Simulate
vsim -voptargs=+acc work.tb_time_setting

# Waveform
add wave -r *

# Run
run -all

wave zoom full