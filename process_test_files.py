import os
import re

files_to_process = [
    '/home/datiuemm/Standalone-WDT/test/test.py',
    '/home/datiuemm/Standalone-WDT/test/tb.v',
    '/home/datiuemm/Standalone-WDT/src/run_tb_check_access/tb_check_access.sv',
    '/home/datiuemm/Standalone-WDT/src/run_tb_clk_div/tb_clk_div.v',
    '/home/datiuemm/Standalone-WDT/src/run_tb_time_setting/tb_time_setting.v',
    '/home/datiuemm/Standalone-WDT/src/run_tb_wdt_level/tb_wdt_level_bug.v',
    '/home/datiuemm/Standalone-WDT/src/run_tb_wdt_pulse/tb_wdt_pulse_ok.v',
    '/home/datiuemm/Standalone-WDT/src/run_tb_wdt_system/tb_wdt_system.v',
    '/home/datiuemm/Standalone-WDT/src/test_clk_div_questa/tb_clk_div.v',
    '/home/datiuemm/Standalone-WDT/src/run_tb_check_access/run_tb_check_access.do',
    '/home/datiuemm/Standalone-WDT/src/run_tb_clk_div/run_tb_clk_div.do',
    '/home/datiuemm/Standalone-WDT/src/run_tb_time_setting/run_tb_time_setting.do',
    '/home/datiuemm/Standalone-WDT/src/run_tb_wdt_level/run_tb_wdt_level.do',
    '/home/datiuemm/Standalone-WDT/src/run_tb_wdt_pulse/run_tb_wdt_pulse.do',
    '/home/datiuemm/Standalone-WDT/src/run_tb_wdt_system/run_tb_wdt_system.do',
    '/home/datiuemm/Standalone-WDT/src/test_clk_div_questa/test_div_clock.do'
]

subs = {
    'giảm!': 'decreased!',
    'bị decrement nhiều lần khi tick=1': 'decremented multiple times when tick=1',
    'hệ thống hoạt động đúng @64MHz': 'system works correctly @64MHz',
    'behavior đúng (decrement + reload)': 'correct behavior (decrement + reload)',
    'sai số lần xử lý': 'incorrect processing count'
}

for f in files_to_process:
    if not os.path.exists(f):
        continue
        
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
        
    # Translate prints
    for vn, en in subs.items():
        content = content.replace(vn, en)
        
    # Strip comments
    if f.endswith('.v') or f.endswith('.sv'):
        # avoid matching // inside string literals (optional edge case, assume none)
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        content = re.sub(r'//.*', '', content)
    elif f.endswith('.py'):
        content = re.sub(r'#.*', '', content)
    elif f.endswith('.do'):
        content = re.sub(r'#.*', '', content)
        content = re.sub(r'//.*', '', content)
        
    with open(f, 'w', encoding='utf-8') as file:
        file.write(content)

print("Done processing files")
