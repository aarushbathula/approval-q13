"""External wall/RSS supervisor. One solver child at a time; stdlib only."""
import ctypes, ctypes.util, json, os, resource, signal, subprocess, sys, time
from pathlib import Path


def own_peak(usage=None):
    value=(usage or resource.getrusage(resource.RUSAGE_SELF)).ru_maxrss
    return value if sys.platform=='darwin' else value*1024


def rss_reader():
    if sys.platform!='darwin': raise RuntimeError('Live RSS guard validated on Darwin only')
    library=ctypes.CDLL(ctypes.util.find_library('proc'))
    fn=library.proc_pidinfo
    fn.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int]
    fn.restype=ctypes.c_int
    def read(pid):
        data=ctypes.create_string_buffer(4096)
        size=fn(pid,4,0,data,len(data))
        if size==0:return None  # child may have exited between wait4 and this call
        if size<16:raise RuntimeError('Unexpected proc_taskinfo length')
        return int.from_bytes(data.raw[8:16],sys.byteorder)
    return read


def supervise(command, timeout, memory_bytes, log, record=None):
    start_wall=time.time();start_mono=time.monotonic();read=rss_reader()
    peak_polled=0;reason=None;usage=None;status=None
    with Path(log).open('a') as output:
        process=subprocess.Popen(command,stdout=output,stderr=subprocess.STDOUT)
        base={'pid':process.pid,'timeout_seconds':timeout,'memory_limit_bytes':memory_bytes,'status':'RUNNING'}
        if record:Path(record).write_text(json.dumps(base,indent=2)+'\n')
        try:
            while True:
                done,status,usage=os.wait4(process.pid,os.WNOHANG)
                if done:break
                current=read(process.pid)
                if current is not None:peak_polled=max(peak_polled,current)
                elapsed=max(time.time()-start_wall,time.monotonic()-start_mono)
                reason='MEMORY' if peak_polled>memory_bytes else ('TIMEOUT' if elapsed>=timeout else None)
                if reason:
                    process.kill();_,status,usage=os.wait4(process.pid,0);break
                time.sleep(min(0.05,max(0.001,timeout-elapsed)))
        except BaseException:
            try:process.kill()
            except ProcessLookupError:pass
            try:_,status,usage=os.wait4(process.pid,0)
            except ChildProcessError:pass
            raise
        finally:
            if status is not None:process.returncode=os.waitstatus_to_exitcode(status)
    peak=max(peak_polled,own_peak(usage))
    if peak>memory_bytes:reason='MEMORY'
    row=dict(base,status=reason or ('EXITED' if process.returncode==0 else 'ERROR'),
             exit_code=process.returncode,wall_seconds=max(time.time()-start_wall,time.monotonic()-start_mono),
             monotonic_seconds=time.monotonic()-start_mono,peak_memory_bytes=peak,polled_peak_memory_bytes=peak_polled)
    if record:Path(record).write_text(json.dumps(row,indent=2)+'\n')
    return row
