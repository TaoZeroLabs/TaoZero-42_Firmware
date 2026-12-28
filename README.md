# TaoZero-42 left-half switch test with grouped pins

Standalone Super52840 / XIAO nRF52840 build for ZMK v0.3. Only the left half is needed. The original Corne files remain in config but this build uses taozero_test.

| PCB pads in order | XIAO pins | Clone markings |
|---|---|---|
| Rows 7, 8, 9, 10 | D10, D9, D8, D7 | 115, 114, 113, 112 |
| Columns 20, 19, 18, 17, 16, 15 | D1, D2, D3, D4, D5, D6 | 003, 028, 029, 004, 005, 111 |

Use USB power for the bench test. Leave D0 (002) free. With USB at the top and components facing you, columns run down the left edge and rows down the right edge. Double-tap reset and copy the extracted UF2 from the branch's firmware artifact to XIAO-SENSE.

In a text editor with a US QWERTY layout and Caps Lock off, press each row left to right, then the thumbs. Expect `1qwert2asdfg3zxcvb456` without spaces or line breaks. Each character should appear once. A missing group of six suggests a row connection. Missing keys in a vertical line suggest a column connection.

USB and Bluetooth are enabled. This diagnostic build omits split pairing, deep sleep, the custom battery LED module and Studio.
