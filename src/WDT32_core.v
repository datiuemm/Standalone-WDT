
`default_nettype    none

module WDT32_core (
		input wire          clk,
		input wire          rst_n,
		input wire          WDTEN, // = 1 Enable
		input wire [31:0]   WDTLOAD, //Reload Value
		input wire			WDTFEED,

		output reg         WDTTO //TimeOut
		//output reg [31:0]   WDTMR //Timer

);

	//assign	WDTTO = WDTEN & (WDTMR == 32'd0);
	// WDTimer
	reg [31:0]   WDTMR;
always @(posedge clk or negedge rst_n)
begin
	if(!rst_n) begin
		WDTMR <= 32'h0000_0000;
		WDTTO <= 1'b0;
	end
	else begin
		// Timer logic
		if(WDTEN == 1'b0)
			WDTMR <= WDTLOAD;
		else if (WDTFEED == 1'b1)
			WDTMR <= WDTLOAD;
		else if(WDTTO == 1'b1)
			WDTMR <= WDTLOAD;
		else 
			WDTMR <= WDTMR - 32'd1;

		// Timeout logic
		WDTTO <= WDTEN & (WDTMR == 32'd0);
	end
end

endmodule
