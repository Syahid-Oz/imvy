from ...patch import PythonPatch

CRASH_HANDLER = r'''def handleUncaughtException(serviceProvider, userAccount, exc_info, dialogFactory=imvu.dialog, submitImvuBug=None, aw=imvu.avatarwindow):
    submitImvuBug = submitImvuBug or imvu.bugreport.submitImvuBug
    traceArr = format_exception_with_arguments(*exc_info)
    tracebackStr = ('').join(traceArr)
    logger.exception('Error caught in main')
    bugkey = imvu.bugreport.get_traceback_bugkey(tracebackStr)
    logger.info('bugkey: %r', bugkey)
    tracebackStr = tracebackStr.replace('\n', '\r\n')
    catchPaintingCrash(serviceProvider)
    imvu.bugreport.notifyCrashEvent(userAccount, bugkey)

    crashLogSaved = False
    crashLogFolder = ''
    try:
        import os, time, re, ctypes
        from ctypes import wintypes

        def crashLogDocumentsFolder():
            try:
                class GUID(ctypes.Structure):
                    _fields_ = [('Data1', ctypes.c_ulong),
                                ('Data2', ctypes.c_ushort),
                                ('Data3', ctypes.c_ushort),
                                ('Data4', ctypes.c_ubyte * 8)]
                FOLDERID_Documents = GUID(0xFDD39AD0, 0x238F, 0x46AF, (0xAD, 0xB4, 0x6C, 0x85, 0x48, 0x03, 0x69, 0xC7))
                SHGetKnownFolderPath = ctypes.windll.shell32.SHGetKnownFolderPath
                SHGetKnownFolderPath.argtypes = [ctypes.POINTER(GUID), wintypes.DWORD, wintypes.HANDLE, ctypes.POINTER(ctypes.c_wchar_p)]
                SHGetKnownFolderPath.restype = ctypes.HRESULT
                pPath = ctypes.c_wchar_p()
                hr = SHGetKnownFolderPath(ctypes.byref(FOLDERID_Documents), 0, None, ctypes.byref(pPath))
                if hr == 0 and pPath.value:
                    result = os.path.join(pPath.value, 'IMVY-CrashLogs')
                    ctypes.windll.ole32.CoTaskMemFree(pPath)
                    return result
            except Exception:
                pass
            return os.path.join(os.path.expanduser('~'), 'Documents', 'IMVY-CrashLogs')

        folder = crashLogDocumentsFolder()
        try:
            if not os.path.isdir(folder):
                os.makedirs(folder)
        except Exception:
            folder = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'IMVY-CrashLogs')
            try:
                if not os.path.isdir(folder):
                    os.makedirs(folder)
            except Exception:
                folder = ''

        if folder:
            try:
                if not os.path.isdir(folder):
                    os.makedirs(folder)
                timestamp = time.strftime('%Y%m%d-%H%M%S')
                logPath = os.path.join(folder, 'crash-%s.log' % timestamp)
                if os.path.exists(logPath):
                    logPath = os.path.join(folder, 'crash-%s-1.log' % timestamp)
                try:
                    imvyVersion = imvu.__version__
                except Exception:
                    imvyVersion = 'unknown'
                safeTrace = tracebackStr
                safeTrace = re.sub(r'https?://\S+', '[URL]', safeTrace)
                safeTrace = re.sub(r'\b[\w.+-]+@[\w.-]+\.\w+\b', '[EMAIL]', safeTrace)
                safeTrace = re.sub(r'\b[0-9a-fA-F]{16,}\b', '[TOKEN]', safeTrace)
                safeTrace = re.sub(r'\b\d{6,}\b', '[ID]', safeTrace)
                for key in ('username', 'avatarName', 'login', 'user_name', 'avatar_name'):
                    safeTrace = re.sub(r'(?i)(%s\s*[:=]\s*[\'"]?)[^\'"\s,)]+' % key, r'\1[REDACTED]', safeTrace)
                content = 'Time: %s\nIMVY version: %s\n\n%s\n' % (time.strftime('%Y-%m-%d %H:%M:%S'), imvyVersion, safeTrace)
                with open(logPath, 'w') as logFile:
                    logFile.write(content)
                crashLogSaved = True
                crashLogFolder = folder
                try:
                    logs = sorted([os.path.join(folder, name) for name in os.listdir(folder) if name.startswith('crash-') and name.endswith('.log')])
                    while len(logs) > 10:
                        os.remove(logs.pop(0))
                except Exception:
                    pass
            except Exception:
                crashLogSaved = False
    except Exception:
        crashLogSaved = False

    try:
        shutdown_all_radio_tools()
    except Exception:
        logger.exception('Could not terminate radio mpg123 during crash handling')

    if serviceProvider is not None:
        serviceProvider.dialogFactory
        serviceProvider.translationTable

    if crashLogSaved:
        crashMessage = 'IMVY has encountered a problem. A crash log was saved on your PC and was not sent to IMVU.'
    else:
        crashMessage = 'IMVY has encountered a problem. It was not sent to IMVU.'

    def doWork():
        try:
            try:
                if not imvu.platform.isOsSupported():
                    if serviceProvider is not None:
                        dialogFactory.ShowModalInformationDialog(serviceProvider.translationTable.LS('IMVU Error'), crashMessage)
                    else:
                        dialogFactory.ShowModalInformationDialog('IMVU Error', crashMessage)
                    shouldReport = False
                elif imvu.bugreport.shouldAutoReport():
                    if serviceProvider is not None:
                        dialogFactory.ShowModalInformationDialog(serviceProvider.translationTable.LS('IMVU Error'), crashMessage)
                    else:
                        dialogFactory.ShowModalInformationDialog('IMVU Error', crashMessage)
                    shouldReport = False
                else:
                    if serviceProvider is not None:
                        dialog = dialogFactory.ErrorDialog(title=serviceProvider.translationTable.LS('IMVU Error'), prompt=crashMessage, value=tracebackStr)
                    else:
                        dialog = dialogFactory.ErrorDialog(title='IMVU Error', prompt=crashMessage, value=tracebackStr)
                    shouldReport = False
                if shouldReport:
                    imvu.bugreport.reportCrash(serviceProvider, userAccount, dialogFactory, bugkey, tracebackStr, submitImvuBug)
                else:
                    logger.info('user opted not to submit bug')
            except:
                logger.exception('Error caught trying to put up dialog, exiting the app')
                if serviceProvider is not None:
                    dialogFactory.ShowModalInformationDialog(title=serviceProvider.translationTable.LS('IMVU Error'), text=crashMessage)
                else:
                    dialogFactory.ShowModalInformationDialog(title='IMVU Error', text=crashMessage)
                raise

        finally:
            logger.info("Signalling 'caught crash' to quality agent")
            aw.SignalCaughtCrash()

        return

    imvu.splash.hide()
    thread.runOnThreadAndBlock(doWork, 'handleUncaughtException')
    return
'''


class CrashPatch(PythonPatch):
    def __init__(self):
        super(CrashPatch, self).__init__()

        self.register('CRASH_0', 'imvu/bugreport/__init__.py', r"supplement \+= u'")
        self.register('CRASH_4', 'imvu/bugreport/__init__.py', r'def notifyClientSessionEvent\(userAccount, event, blocking=False\):')
        self.register('CRASH_1', 'imvu/bugreport/__init__.py', r'def notifyCrashEvent')
        self.register('CRASH_2', 'imvu/bugreport/__init__.py', r"notifyClientSessionEvent\(userAccount, \{'event_type': description, 'bugkey': bugkey\}\)")
        self.register('CRASH_3', 'imvu/bugreport/windows.py', r'def handleUncaughtException')

    NOTIFY_FUNCTION = r'''def notifyClientSessionEvent(userAccount, event, blocking=False):
        try:
            if isinstance(event, dict):
                eventType = event.get('event_type', '')
            else:
                eventType = ''
        except Exception:
            eventType = ''
        if eventType in ('session_crash', 'session_unreliable_crash', 'session_unrecoverable_error') or 'unclean' in str(eventType).lower():
            return
        if userAccount:
            try:
                userAccount.notifyClientSessionEvent(event=event, blocking=blocking)
            except Exception:
                logger.exception('error during notifyClientSessionEvent()')
    
        return
    '''

    def patch(self, context):
        if context.pattern == 'CRASH_4':
            context.write(self.NOTIFY_FUNCTION)
            context.skip(8)
        elif context.pattern == 'CRASH_0':
            context.write("supplement += u'\\n\\n--\\n\\n'", indent=4)
            context.skip(4)
        elif context.pattern == 'CRASH_1':
            context.write(context.line)
            context.skip(2)
            context.write('return', indent=1)
        elif context.pattern == 'CRASH_2':
            context.write('pass', indent=2)
        elif context.pattern == 'CRASH_3':
            context.write(CRASH_HANDLER)
            context.skip(1)
            while context.line is not None and "thread.runOnThreadAndBlock(doWork, 'handleUncaughtException')" not in context.line:
                context.skip(1)
            context.skip(2)
