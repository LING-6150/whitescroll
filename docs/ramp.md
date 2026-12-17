# Interrupt a lesson and change the problem

[Watch or download the recording](ramp.mp4) · [English guide](../README.md) · [中文说明](../README.zh-CN.md)

The recording shows one continuous Chrome session at normal speed. Playwright drives the pointer and keyboard. The app sends the selected arrow and the typed question to the running local model. The keyless demo can replay the same problem using its built-in explanations.

## Follow the lesson · 跟着录屏操作

| Time | What happens | 操作与结果 |
| --- | --- | --- |
| 00:00 | Choose **Friction on a ramp** in Resources, create the lesson and choose **Listen**. | 打开普通斜面课，开始朗读。 |
| 00:12 | A 2 kg block slides downhill on a 30° ramp. Weight points down and the normal force is perpendicular to the ramp. | 木块下滑，重力竖直向下，支持力垂直于斜面。 |
| 00:24 | Tap the red **Friction** label to interrupt. Type the question below. | 点红色摩擦力标签打断讲解，输入下方的问题。 |
| 00:32 | Check **Tutor · Model** on the board and in Chat. | 板书和聊天区都显示模型回答。摩擦力阻碍相对滑动，所以沿斜面向上。 |
| 00:39 | Send **改成上滑** and draw an uphill arrow. | 改成上滑，故意把摩擦力画向上坡。 |
| 00:43 | Compare the dashed prediction with the red downhill correction. | 对照紫色虚线和红色纠正箭头。 |
| 00:47 | **Continue** updates the diagram. **Resume** starts a new narration after synthesis. | 确认改题，图和讲稿一起更新。新语音合成后，从上滑情境重新讲起。 |
| 01:02 | **Undo** brings back the downhill problem and the answer. | 撤销改题，恢复下滑和原来的问答。 |

> **Question** — Why does the red arrow point uphill while the block slides downhill? Answer in one short sentence.
>
> **Qwen3-4B** — Kinetic friction points uphill because it opposes the block's motion down the ramp.

Only this free-form answer comes from Qwen. Whitescroll calculates the diagram, checks the prediction and handles the motion change. At μₖ = 0.20 and g = 9.8 m/s², friction stays at 3.39 N and reverses direction. Acceleration points downhill in both cases, changing from 3.20 to 6.60 m/s².

## Recording conditions · 录制条件

Recorded from `4052533` at 1440 × 960 and 30 fps on an Apple M3 with 16 GB unified memory. The session used llama.cpp b13385, Qwen3-4B Q4_K_M, 4,096 context tokens, four threads and local Kokoro speech. Image generation and SSD snapshots were off. The video uses browser frames and the decoded Kokoro audio, aligned to the browser's play and stop events.

| Time from submitting the same question | First visible board text | First complete sentence |
| --- | ---: | ---: |
| First request after model load | 11.819 s | 13.978 s |
| Recorded repeat, 1,270 of 1,271 prompt tokens reused | 0.306 s | 2.123 s |

For a separate comparison of 4B and 27B on an RTX 3070, see [the Windows measurements](../RESEARCH.md#interrupting-a-lesson-on-windows). These are individual observations. The repeat decoded a new answer with a warm prompt. After the motion changed, the new speech took 5.53 s to start from **Resume**. For a machine without local weights, start with the [static demo](../README.md#try-the-static-demo) or [connect a hosted tutor](../README.md#set-up-the-full-app).

录屏全程原速，鼠标和键盘由 Playwright 控制，语音来自浏览器实际播放的 Kokoro 音频。仅自由追问由本地 Qwen 生成，受力图和预测判定由程序计算。表格第一行为加载模型后首次提问，第二行为录屏中的同题热态追问。两次均为单次观察。改题后需要重新合成语音，本次等待约 5.53 秒。以上数据仅对应这台 Mac。另见 [Windows RTX 3070 的独立实测](../RESEARCH.md#interrupting-a-lesson-on-windows)。这两台机器的测试结果不能推算最低配置。
