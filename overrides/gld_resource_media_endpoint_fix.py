from pathlib import Path
import re, subprocess, sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")
marker = "GLD_RESOURCE_MEDIA_ENDPOINT_FIX_V1"
if marker in source:
    print("Resource media endpoint fix already installed.")
    raise SystemExit(0)

scripts = re.findall(r"<script\\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one dashboard inline script, found {len(scripts)}.")

# Resource uploads must use MediaUploadController::uploadResource. The legacy
# /media endpoint returns success without creating ResourceFile/media-asset rows;
# /files is the existing controller route that persists both records.
wrapper = r"""
// GLD_RESOURCE_MEDIA_ENDPOINT_FIX_V1
(function(){
  if(window.__gldResourceMediaEndpointFix) return;
  window.__gldResourceMediaEndpointFix = true;
  const nativeFetch = window.fetch.bind(window);
  window.fetch = function(input, init){
    const rawUrl = typeof input === 'string' ? input : (input && input.url) || '';
    const method = String((init && init.method) || (input && input.method) || 'GET').toUpperCase();
    if(method === 'POST' && /\\/api\\/v1\\/admin\\/resources\\/\\d+\\/media(?:[?#]|$)/.test(rawUrl)){
      const target = rawUrl.replace(/(\\/api\\/v1\\/admin\\/resources\\/\\d+)\\/media(?=([?#]|$))/, '$1/files');
      if(typeof input === 'string') input = target;
      else if(typeof Request !== 'undefined' && input instanceof Request) input = new Request(target, input);
      else input = target;
    }
    return nativeFetch(input, init);
  };
})();
"""
js = scripts[0]
if "GLD_RESOURCE_MEDIA_ENDPOINT_FIX_V1" not in js:
    js += "\\n" + wrapper
    check = Path("/tmp/gld-resource-media-endpoint-fix.js")
    check.write_text(js, encoding="utf-8")
    subprocess.run(["node", "--check", str(check)], check=True)
    # Replace only the single inline script body, preserving its tag and attributes.
    match = re.search(r"(<script\\b[^>]*>)(.*?)(</script>)", source, flags=re.S | re.I)
    if not match or len(re.findall(r"<script\\b[^>]*>.*?</script>", source, flags=re.S | re.I)) != 1:
        raise SystemExit("Could not safely replace the dashboard inline script.")
    source = source[:match.start(2)] + js + source[match.end(2):]
    view.write_text(source, encoding="utf-8")
print("Resource media POST requests now use the persistent /files upload route; dashboard JavaScript syntax OK.")
