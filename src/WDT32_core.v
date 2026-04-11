

`timescale          1ns/1ps
`default_nettype    none

module WDT32_core (
		input wire          clk,
		input wire          rst_n,
		input wire          WDTEN, // = 1 Enable
		input wire [31:0]   WDTLOAD, //Reload Value
		input wire			WDTFEED,

		output reg         WDTTO, //TimeOut
		output reg [31:0]   WDTMR //Timer

);

	//assign	WDTTO = WDTEN & (WDTMR == 32'd0);
	// WDTimer
	always @(posedge clk or negedge rst_n)
	begin
		if(!rst_n) begin
			WDTMR <= 32'h0000_0000;
			WDTTO <= 0;
		end
		else if(WDTEN == 1'b0)
			WDTMR <= WDTLOAD;
		else if (WDTFEED == 1'b1 && WDTEN == 1'b1)
			WDTMR <= WDTLOAD;
		else if(WDTTO == 1'b1)
			WDTMR <= WDTLOAD;
		else 
			WDTMR <= WDTMR - 32'd1;
		
		WDTTO <= WDTEN & (WDTMR == 32'd0);
	end

endmodule
