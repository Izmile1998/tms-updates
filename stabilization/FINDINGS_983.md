# 1.0.983

Fuel › Report and Purchases: a column header under the mouse turned pale and its white text could not be read.
Cause: an app-wide header hover colour was applied on top of Fuel's blue headers.

| | Before (1.0.982) | Now (1.0.983) |
|---|---|---|
| Header under the mouse | pale background, white text (unreadable) | blue background, white text |

Tests: hover check on every Report and Purchases header (23 headers, 0 wrong; 1.0.982 had all wrong); 982 suite 56 pass, 0 fail; smoke test clean.
State Mileage headers are light with dark text and were already readable.

## Published
Published to live on Dec 11.
