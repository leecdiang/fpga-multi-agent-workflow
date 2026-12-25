// One-entry, registered ready/valid stage. The optional fault models a
// payload enable that incorrectly depends on the previous stall.
module stage #(
    parameter bit INJECT_REPLAY = 0
) (
    input  logic       clk, reset,
    input  logic       in_valid,
    output logic       in_ready,
    input  logic [7:0] in_tag,
    output logic       out_valid,
    input  logic       out_ready,
    output logic [7:0] out_tag
);
    logic was_stalled;

    assign in_ready = !out_valid || out_ready;

    always_ff @(posedge clk) begin
        if (reset) begin
            out_valid   <= 0;
            out_tag     <= 0;
            was_stalled <= 0;
        end else begin
            was_stalled <= out_valid && !out_ready;
            if (in_ready) begin
                out_valid <= in_valid;
                if (in_valid && !(INJECT_REPLAY && was_stalled))
                    out_tag <= in_tag;
            end
        end
    end
endmodule
