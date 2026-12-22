# Approval controls only; this overlay never initiates or captures real payments.
from pathlib import Path
import sys

root = Path(sys.argv[1])
controller = root / 'app/Http/Controllers/Api/V1/FinancialTransactionController.php'
source = controller.read_text(encoding='utf-8')
validation = """        $data = $request->validate([
            'decision' => ['required', Rule::in(['approved', 'rejected', 'requires_changes'])],
            'notes' => ['nullable', 'string', 'max:3000'],
        ]);

        $result = DB::transaction"""
replacement = """        $data = $request->validate([
            'decision' => ['required', Rule::in(['approved', 'rejected', 'requires_changes'])],
            'notes' => ['nullable', 'string', 'max:3000'],
        ]);

        if ($transaction->transaction_type === 'contribution'
            && $data['decision'] === 'approved'
            && strlen(trim((string) ($data['notes'] ?? ''))) < 10) {
            return response()->json(['message' => 'Une note de rapprochement indépendante (10 caractères minimum) est obligatoire.'], 422);
        }

        $result = DB::transaction"""
if source.count(validation) != 1:
    raise SystemExit('GLD Finance safeguards: approval validation anchor missing or ambiguous.')
source = source.replace(validation, replacement, 1)
status_anchor = """            if ($locked->status !== 'submitted') {
                return response()->json([
                    'message' => 'Seules les opérations soumises peuvent être examinées.',
                ], 422);
            }

            if ((int) $locked->recorded_by"""
status_replacement = """            if ($locked->status !== 'submitted') {
                return response()->json([
                    'message' => 'Seules les opérations soumises peuvent être examinées.',
                ], 422);
            }

            if ($locked->transaction_type === 'contribution'
                && $data['decision'] === 'approved'
                && ! $locked->receipts()->exists()) {
                return response()->json(['message' => 'Ajoutez et vérifiez au moins un justificatif privé avant d’approuver cette contribution.'], 422);
            }

            if ((int) $locked->recorded_by"""
if source.count(status_anchor) != 1:
    raise SystemExit('GLD Finance safeguards: locked approval anchor missing or ambiguous.')
source = source.replace(status_anchor, status_replacement, 1)
controller.write_text(source, encoding='utf-8')
if "Une note de rapprochement indépendante" not in source or "justificatif privé" not in source:
    raise SystemExit('GLD Finance safeguards: inserted approval safeguards were not found.')
print('GLD Finance safeguards: contribution approval now requires a private receipt and a documented independent reconciliation note.')
