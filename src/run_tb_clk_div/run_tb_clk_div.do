# Clean
vlib work

# Compile
vlog ../clk_div.v
vlog tb_clk_div.v

# Simulate
vsim -voptargs=+acc work.tb_clk_div

# Waveform
add wave -r *

# Run
run -all

# Zoom full
wave zoom full