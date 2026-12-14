from lab import *
with (D/'worker.lock').open('a+b') as f:
    f.seek(0)
    msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
    import lab_drafts
    try:lab_drafts.run()
    except SystemExit as exc:
        emit(standby=str(exc))
        raise
