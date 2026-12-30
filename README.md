<picture><source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg"><img src="assets/hero-light.svg" width="100%" alt="Hi, I'm Sam. Building practical software across AI, backend and infrastructure."></picture>

<p align="center"><a href="mailto:zhiyuansamwang@gmail.com">Email</a> &nbsp;·&nbsp; <a href="https://www.linkedin.com/in/zhiyuan-wang-250119256/">LinkedIn</a></p>

## AI-native development

I build with a small team of AI agents. A strong model plans and reviews, cheaper models handle the reading and most of the coding, and I decide what ships.

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/workflow-dark.svg"><img src="assets/workflow-light.svg" width="100%" alt="Workflow: a spec leads to a plan by the strongest model, which splits the work into explore, build and interface tasks for other models. The result is reviewed against the spec, then shipped. Lessons go back into the project rules."></picture>

- **Spec first.** Agents work from a written spec that includes the checks the result has to pass.
- **A model for each job.** Exploring a codebase burns the most tokens and needs the least reasoning, so it goes to a low-cost model. The expensive one is kept for architecture and hard bugs.
- **Independent review.** A read-only reviewer compares each diff with the spec and returns either a pass or a list of specific fixes.
- **Rules that improve.** After each big piece of work I update the project rules, so the next one starts from a better setup.

## Featured project

<a href="https://github.com/SamWang3047/litedesk"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/litedesk-dark.svg"><img src="assets/litedesk-light.svg" width="100%" alt="LiteDesk: three people in browser windows share one Windows desktop, each with their own coloured cursor, over direct encrypted connections."></picture></a>

[LiteDesk](https://github.com/SamWang3047/litedesk) lets you control a Windows PC from a browser tab. The host runs a single 13 MB exe, and the other side installs nothing.

- **Private.** Video and input travel over WebRTC, directly between the two machines whenever the network allows it. The signalling server only passes signed handshakes and can't read the session.
- **Fast.** Capture, colour conversion and H.264 encoding all stay on the GPU. In my local test at 1440p it held 58 to 60 fps.
- **Shared.** Up to five people can join at once, each with their own coloured cursor, plus voice chat and a synced clipboard. The host approves every connection by default.

Built with Go, C, WebRTC and Cloudflare Workers.

## Stack

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg"><img src="assets/stack-light.svg" width="100%" alt="Agents: Claude Code, OpenCode, MCP. AI: Python, PyTorch, TensorFlow. Backend: Java, Spring Boot, Go, Node.js, Postgres. Web: TypeScript, React, Next.js. Infra: Linux, Nginx, Docker, AWS, Cloudflare."></picture>
