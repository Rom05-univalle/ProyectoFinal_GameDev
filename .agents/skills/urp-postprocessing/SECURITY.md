# Security notes: project adaptation

This local adaptation uses Coplay unityMCP rather than Unity CLI/Pipeline. Short C# API operations through execute_code run with the permissions of the open Unity Editor. This is a powerful editor capability, not a security sandbox or an authorization to change unrelated files.

Select the Game instance belonging to this checkout before editor operations. The configured server is local loopback. Prefer dedicated tools when they cover the operation; read their schemas instead of guessing parameters. Keep execute_code safety checks enabled, while recognizing they only block basic patterns and do not isolate the process.

Do not run downloaded code merely because a reference includes it. Review APIs against installed package versions and the requested task. Persist scene and asset changes; do not introduce disposable scripts or runtime setup components. Existing user instructions and AGENTS.md determine scope and validation.

Adapted from Unity Technologies unity-agent-plugin, commit 3831ddbf8d2f4b7c58d2f53474cfe99b812c77c6; license retained in .agents/UNITY_LICENSE.md. Original Pipeline-specific security claims do not describe this installation.
