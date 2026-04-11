`timescale 1ns/1ps
`default_nettype none

module tb_check_access;

    reg clk;
    reg rst_n;
    reg [7:0] uio_in;
    reg [1:0] pwd_sel;

    wire WDTFEED;
    wire AE;

    // Khởi tạo DUT
    check_access dut (
        .clk(clk),
        .rst_n(rst_n),
        .uio_in(uio_in),
        .pwd_sel(pwd_sel),
        .WDTFEED(WDTFEED),
        .AE(AE)
    );

    // Clock 10ns
    always #5 clk = ~clk;

    // Biến thống kê
    integer total_cnt = 0;
    integer pass_cnt  = 0;

    // ==========================================
    // TASK KIỂM TRA (CHECK)
    // ==========================================
    task do_check;
        input exp_feed;
        input exp_ae;
        begin
            total_cnt = total_cnt + 1;
            #1; // Đợi logic kết hợp ổn định
            if (WDTFEED === exp_feed && AE === exp_ae) begin
                pass_cnt = pass_cnt + 1;
                $display("[PASS] t=%0t | SEL=%b | IN=%b | DUT_FIB=%d | F=%b AE=%b", 
                          $time, pwd_sel, uio_in, dut.fib, WDTFEED, AE);
            end else begin
                $display("[FAIL] t=%0t | SEL=%b | IN=%b | DUT_FIB=%d | Expected(F=%b AE=%b) Got(F=%b AE=%b)", 
                          $time, pwd_sel, uio_in, dut.fib, exp_feed, exp_ae, WDTFEED, AE);
            end
        end
    endtask

    // ==========================================
    // MAIN TEST STRATEGY
    // ==========================================
    initial begin
        // Khởi tạo
        clk = 0;
        rst_n = 0;
        uio_in = 0;
        pwd_sel = 0;

        // Reset
        repeat(2) @(posedge clk);
        rst_n = 1;
        @(posedge clk);
        $display("\n--- SYSTEM RESET DONE ---\n");

        // --------------------------------------
        // CASE 1: MODE 00 - Direct Access
        // --------------------------------------
        $display("Testing Mode 00: Direct Access...");
        pwd_sel = 2'b00;
        uio_in  = 8'b0000_0001; do_check(1, 0); // Feed = 1
        uio_in  = 8'b1111_1110; do_check(0, 0); // Feed = 0
        @(posedge clk);

        // --------------------------------------
        // CASE 2: MODE 01 - Static Password (86)
        // --------------------------------------
        $display("\nTesting Mode 01: Static Password (Default=86)...");
        pwd_sel = 2'b01;
        
        // Đúng pass (86 = 7'b1010110) + Feed(1) = 8'b10101101 (173 decimal)
        uio_in = 8'b1010_1101; do_check(1, 0);
        
        // Sai pass + Feed(1) -> AE phải lên
        uio_in = 8'b0000_0001; do_check(0, 1);
        
        // Sai pass + Feed(0) -> Không có gì xảy ra
        uio_in = 8'b0000_0000; do_check(0, 0);
        @(posedge clk);

        // --------------------------------------
        // CASE 3: MODE 11 - Fibonacci Dynamic
        // --------------------------------------
        $display("\nTesting Mode 11: Fibonacci Sequence...");
        pwd_sel = 2'b11;

        // Chúng ta sẽ chạy qua 5 số Fibonacci đầu tiên
        // Mỗi lần đợi posedge clk để DUT nhảy số mới, sau đó check
        repeat (10) begin
            @(negedge clk); // Đưa dữ liệu ở cạnh xuống để ổn định cho cạnh lên
            uio_in = {dut.fib, 1'b1}; // Thử password đúng
            do_check(1, 0);
            
            uio_in = {~dut.fib, 1'b1}; // Thử password sai
            do_check(0, 1);
            
            @(posedge clk); // Đợi để DUT update Fibonacci mới
        end

        // --------------------------------------
        // TỔNG KẾT
        // --------------------------------------
        $display("\n==================================");
        $display("FINAL REPORT");
        $display("TOTAL TESTS: %0d", total_cnt);
        $display("PASSED     : %0d", pass_cnt);
        $display("FAILED     : %0d", total_cnt - pass_cnt);
        $display("==================================\n");
        
        $finish;
    end

endmodule