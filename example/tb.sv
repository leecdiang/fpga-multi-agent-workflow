// Three independent runs. Each starts empty and drains by edge 7.
// A and C use the reference stage. B selects the fault-injected stage.
module tb;
    bit clk, reset, in_valid, out_ready;
    logic [7:0] in_tag;
    wire in_ready[0:1], out_valid[0:1];
    wire [7:0] out_tag[0:1];

    for (genvar j = 0; j < 2; j++) begin : variants
        stage #(.INJECT_REPLAY(j == 1)) dut (
            .clk, .reset, .in_valid, .in_tag, .out_ready,
            .in_ready(in_ready[j]), .out_valid(out_valid[j]), .out_tag(out_tag[j])
        );
    end

    task automatic capture(input string name, input bit fault, input bit repeat_input);
        int sent;
        sent = 0;
        reset = 1;
        in_valid = 0;
        out_ready = 0;
        #5 clk = 1;
        #5 clk = 0;
        reset = 0;
        for (int cycle = 1; cycle <= 7; cycle++) begin
            in_valid = sent < 4;
            in_tag = (repeat_input && sent == 2) ? 42 : 41 + sent;
            out_ready = (cycle != 3 && cycle != 4);
            #5 clk = 1;
            // Sample before the nonblocking assignments update the stage.
            $display("%s,%0d,%b,%b,%0d,%b,%b,%0d", name, cycle,
                     in_valid, in_ready[fault], in_valid ? in_tag : 0,
                     out_valid[fault], out_ready, out_valid[fault] ? out_tag[fault] : 0);
            if (in_valid && in_ready[fault]) sent++;
            #5 clk = 0;
        end
        if (sent != 4 || out_valid[fault]) $fatal(1, "Incomplete capture");
    endtask

    initial begin
        $display("run,cycle,in_valid,in_ready,in_tag,out_valid,out_ready,out_tag");
        capture("A", 0, 0);
        capture("B", 1, 0);
        capture("C", 0, 1);
    end
endmodule
