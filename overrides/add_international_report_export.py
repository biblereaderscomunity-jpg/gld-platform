from pathlib import Path
import sys

root = Path(sys.argv[1])
controller = root / 'app/Http/Controllers/Api/V1/Admin/InternationalReportController.php'
routes = root / 'routes/api.php'
dashboard = root / 'resources/views/dashboard.blade.php'
for path in (controller, routes, dashboard):
    if not path.is_file():
        raise SystemExit(f'GLD report export: required source file missing: {path}')

s = controller.read_text(encoding='utf-8')
if 'function export(Request $request)' not in s:
    if 'use Symfony\\Component\\HttpFoundation\\StreamedResponse;' not in s:
        anchor = 'use Illuminate\\Support\\Facades\\DB;'
        if s.count(anchor) != 1:
            raise SystemExit('GLD report export: controller import anchor not found uniquely.')
        s = s.replace(anchor, anchor + '\nuse Symfony\\Component\\HttpFoundation\\StreamedResponse;', 1)
    method = r'''

    public function export(Request $request): StreamedResponse
    {
        $report = $this->__invoke($request)->getData(true);
        $rows = [
            ['Rubrique', 'Indicateur', 'Valeur', 'Devise', 'Nombre'],
            ['Rapport GLD', 'Généré le', $report['generated_at'] ?? now()->toIso8601String(), '', ''],
        ];
        foreach (['organization' => 'Organisation', 'training' => 'Formation', 'communication' => 'Communication', 'youth' => 'Jeunesse'] as $key => $label) {
            foreach (($report[$key] ?? []) as $metric => $value) {
                if (is_scalar($value) || $value === null) {
                    $rows[] = [$label, (string) $metric, $value ?? '', '', ''];
                }
            }
        }
        foreach (($report['missions_by_status'] ?? []) as $item) {
            $rows[] = ['Missions', (string) ($item['status'] ?? 'Statut'), $item['total'] ?? 0, '', ''];
        }
        foreach (($report['projects_by_status'] ?? []) as $item) {
            $rows[] = ['Projets', (string) ($item['status'] ?? 'Statut'), $item['total'] ?? 0, '', ''];
        }
        foreach (($report['finance_by_currency'] ?? []) as $item) {
            $rows[] = ['Finances approuvées', 'Montant net', $item['amount'] ?? 0, (string) ($item['currency'] ?? ''), $item['transaction_count'] ?? 0];
        }
        $filename = 'gld-rapport-international-' . now()->format('Ymd-His') . '.csv';
        return response()->streamDownload(function () use ($rows): void {
            $output = fopen('php://output', 'wb');
            if ($output === false) {
                return;
            }
            fwrite($output, "\xEF\xBB\xBF");
            foreach ($rows as $row) {
                fputcsv($output, $row, ';', '"', '');
            }
            fclose($output);
        }, $filename, ['Content-Type' => 'text/csv; charset=UTF-8']);
    }
'''
    end = s.rfind('\n}')
    if end < 0:
        raise SystemExit('GLD report export: controller class ending not found.')
    s = s[:end] + method + s[end:]
    controller.write_text(s, encoding='utf-8')

r = routes.read_text(encoding='utf-8')
route_anchor = "        Route::get('/admin/international-reports', InternationalReportController::class)\n            ->middleware('can:view-international-dashboard');"
export_route = "        Route::get('/admin/international-reports/export.csv', [InternationalReportController::class, 'export'])\n            ->middleware('can:view-international-dashboard');\n"
if "'/admin/international-reports/export.csv'" not in r:
    if r.count(route_anchor) != 1:
        raise SystemExit('GLD report export: protected report route anchor not found uniquely.')
    r = r.replace(route_anchor, export_route + route_anchor, 1)
    routes.write_text(r, encoding='utf-8')

v = dashboard.read_text(encoding='utf-8')
if 'id="gldReportExport"' not in v:
    toolbar_anchor = '<h2 style="margin:0">' + '$' + '{escapeHtml(m.label)}</h2><button type="button" onclick="closeModule()">Retour au tableau de bord</button>'
    toolbar_replacement = '<h2 style="margin:0">' + '$' + '{escapeHtml(m.label)}</h2>' + '$' + "{m.key==='international_reports'?'<button type=\"button\" id=\"gldReportExport\">Exporter CSV pour Excel</button>':''}" + '<button type="button" onclick="closeModule()">Retour au tableau de bord</button>'
    if v.count(toolbar_anchor) != 1:
        raise SystemExit('GLD report export: dashboard toolbar anchor not found uniquely.')
    v = v.replace(toolbar_anchor, toolbar_replacement, 1)
    function_anchor = 'async function openModule(index){'
    export_function = r'''async function exportInternationalReportCsv(){
 const button=$('gldReportExport');if(!button)return;
 const original=button.textContent;button.disabled=true;button.textContent='Préparation…';
 try{
  const response=await api('/api/v1/admin/international-reports/export.csv',{headers:{'Accept':'text/csv'}});
  if(!response.ok){let message='Erreur '+response.status;try{const data=await response.json();message=data.message||message;}catch(e){}throw new Error(message);}
  const blob=await response.blob();const url=URL.createObjectURL(blob);const link=document.createElement('a');
  link.href=url;link.download='gld-rapport-international.csv';document.body.appendChild(link);link.click();link.remove();
  window.setTimeout(()=>URL.revokeObjectURL(url),1000);
  button.textContent='Export téléchargé';
 }catch(error){alert('Export impossible : '+error.message);button.textContent=original;}
 finally{button.disabled=false;}
}

'''
    if v.count(function_anchor) != 1:
        raise SystemExit('GLD report export: dashboard module function anchor not found uniquely.')
    v = v.replace(function_anchor, export_function + function_anchor, 1)
    listener_anchors = [
        " const tabs=$('gldModuleTabs'), host=$('moduleLists'); window.currentModuleKey=m.key||'';",
        " const host=$('moduleLists'); window.currentModuleKey=m.key||'';",
    ]
    matches = [anchor for anchor in listener_anchors if v.count(anchor) == 1]
    if len(matches) != 1:
        raise SystemExit('GLD report export: dashboard module host anchor not found uniquely.')
    listener_anchor = matches[0]
    v = v.replace(listener_anchor, listener_anchor + "\n if(m.key==='international_reports') $('gldReportExport').addEventListener('click',exportInternationalReportCsv);", 1)
dashboard.write_text(v, encoding='utf-8')
print('GLD international report CSV export installed (same protected report data; Excel-compatible UTF-8 CSV).')
