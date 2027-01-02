# Int3 review notes

The Int3 archive with SHA-256 `c559711f082115ffc3b184fcf528bc09f97c441c28c0b6183de9504c41a0fc88` remains unchanged.

One diagnostic count in the [verification report](Int3-review/evidence/verification.md) needs correction. The final build emitted **46 warnings in 19 modules**. The earlier count of 47 included a continuation line in a compiler hint. The same 46 warning headers occur in the I9 clean build. The [header comparison](logs/i9-clean-diagnostics.log) identifies the affected modules.

The correction concerns diagnostic counting only. The specification, proofs, compiler output, replay results and digests are unchanged.
