# Sync functions in 1.0.962 (baseline inventory)

| Function | Line | Calls (other sync functions) | Called from (count) |
|---|---|---|---|
| cloudSplit | 10255 |  | 2 |
| cloudNote | 10291 | cloudFlushNow, cloudOutboxSave, cloudSplit, cloudStatusPaint, v54Strip, v962Restore | 6 |
| cloudOutboxSave | 9718 | cloudStatusPaint | 3 |
| cloudRestoreOutbox | 10827 | cloudApply, cloudOutboxSave, cloudRebase | 3 |
| cloudFlush | 10448 | cloudApply, cloudConflictKeep, cloudIsMapKey, cloudMerge, cloudMergeMap, cloudMine, cloudOutboxSave, cloudSeen, cloudStatusPaint, cloudSyncLog, v54Strip, v55Offload, v962Restore | 8 |
| cloudFlushNow | 10434 | cloudApply, cloudConflictKeep, cloudFlush, cloudIsMapKey, cloudMerge, cloudMergeMap, cloudMine, cloudOutboxSave, cloudSeen, cloudStatusPaint, cloudSyncLog, v54Strip, v55Offload, v962Restore | 202 |
| cloudMerge | 10015 | cloudKeyFn, liMergeLineArray, v826GuardHit, v962Pick | 3 |
| cloudMergeMap | 28793 | v962Pick | 2 |
| cloudRebase | 28807 | cloudConflictKeep, cloudIsMapKey, cloudMerge, cloudMergeMap | 1 |
| liMergeLineArray | 10119 | v960LineKeys | 1 |
| cloudPull | 10789 | cloudApply, cloudLocalRead, cloudRestoreOutbox, cloudSeen, cloudSplit, cloudStatusPaint | 7 |
| cloudResync | 10884 | cloudApply, cloudSeen, v959ResyncErr, v960Reconcile, v960Ts | 5 |
| cloudOnChange | 10760 | cloudApply, cloudIsMine, cloudRefetch, cloudSeen | 0 |
| cloudRefetch | 10780 | cloudApply, cloudLocalRead, cloudPull, cloudRestoreOutbox, cloudSeen, cloudSplit, cloudStatusPaint | 4 |
| cloudApply | 10270 | cloudLocalRead, v54Strip | 19 |
| cloudMine | 10758 |  | 1 |
| cloudIsMine | 10759 |  | 1 |
| cloudSeen | 10881 | v960Ts | 9 |
| cloudSubscribe | 10933 | cloudResync, cloudScheduleReconnect, cloudStatusPaint | 3 |
| cloudScheduleReconnect | 10927 | cloudSubscribe | 1 |
| cloudStatusPaint | 28848 | v962CloseFieldItems | 12 |
| cloudReport | 10846 |  | 5 |
| cloudConflictKeep | 28822 | cloudStatusPaint | 5 |
| v955Resolve | 28830 | cloudFlushNow, cloudReport, cloudStatusPaint, v960LineKeys, v960StampInv | 1 |
| v960Reconcile | 10865 | cloudApply, cloudSyncLog | 1 |
| v960Ts | 10863 |  | 2 |
| v960LineKeys | 10859 |  | 3 |
| v960StampInv | 10861 | v960LineKeys | 4 |
| v962Restore | 9993 | cloudApply, cloudRefetch, cloudSyncLog | 3 |
| v962Pick | 10003 |  | 3 |
| v962CloseFieldItems | 28818 | cloudSyncLog | 2 |
| v959ResyncErr | 10883 | cloudApply, cloudResync, cloudSeen, cloudSyncLog, v960Reconcile, v960Ts | 5 |
| cloudSyncLog | 9781 |  | 10 |
| v826GuardHit | 9986 |  | 1 |
| cloudKeyFn | 9723 |  | 2 |
| cloudLocalRead | 10268 |  | 3 |
| cloudRawSet | 9720 |  | -1 |
| v54Strip | 10161 |  | 3 |
| v55Offload | 10240 |  | 4 |
| cloudIsMapKey | 28792 |  | 2 |
