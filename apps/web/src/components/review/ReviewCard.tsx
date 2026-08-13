import { useState } from 'react';
import {
  AlertTriangle,
  ShieldAlert,
  Eye,
  CheckCircle2,
  Save,
  Loader2,
  FileWarning,
  Lock,
} from 'lucide-react';
import type { NormalizedRecord, RecordPatch, MaintenanceCategory } from '@/api/types';
import {
  formatDocumentType,
  formatMaintenanceCategory,
  formatRiskCategory,
  formatConfidence,
  formatCurrency,
} from '@/lib/presentation';
import { Badge } from '@/components/common/Badge';
import { Button } from '@/components/common/Button';
import { Input, Textarea, Select } from '@/components/common/Input';
import { cn } from '@/lib/utils';

interface ReviewCardProps {
  record: NormalizedRecord;
  onSave: (documentId: string, patch: RecordPatch) => void;
  onMarkReviewed: (documentId: string) => void;
  isSaving: boolean;
  isMarkingReviewed: boolean;
}

const MAINTENANCE_CATEGORIES: MaintenanceCategory[] = [
  'maintenance', 'plumbing', 'electrical', 'appliance', 'hvac',
  'fire', 'gas', 'mold', 'security', 'structural', 'water_intrusion', 'other',
];

export function ReviewCard({
  record,
  onSave,
  onMarkReviewed,
  isSaving,
  isMarkingReviewed,
}: ReviewCardProps) {
  const [propertyName, setPropertyName] = useState(record.property.name ?? '');
  const [unitNumber, setUnitNumber] = useState(record.unit.unit_number ?? '');
  const [vendorName, setVendorName] = useState(record.vendor.name ?? '');
  const [description, setDescription] = useState(record.description ?? '');
  const [estimatedCost, setEstimatedCost] = useState(
    record.financial.estimated_cost?.toString() ?? ''
  );
  const [invoiceAmount, setInvoiceAmount] = useState(
    record.financial.invoice_amount?.toString() ?? ''
  );
  const [maintenanceCategory, setMaintenanceCategory] = useState(
    record.maintenance_category ?? ''
  );

  const hasSecurityWarning =
    record.security.prompt_injection_candidate || record.security.prohibited_safety_language;
  const isHardStop = record.risk.hard_stop_candidate;

  const handleSave = () => {
    const patch: RecordPatch = {
      property_name: propertyName || null,
      unit_number: unitNumber || null,
      vendor_name: vendorName || null,
      description: description || null,
      estimated_cost: estimatedCost ? parseFloat(estimatedCost) : null,
      invoice_amount: invoiceAmount ? parseFloat(invoiceAmount) : null,
      maintenance_category: (maintenanceCategory || null) as MaintenanceCategory | null,
    };
    onSave(record.document_id, patch);
  };

  return (
    <div
      className={cn(
        'rounded-lg border bg-white shadow-sm',
        isHardStop ? 'border-red-300 ring-1 ring-red-200' : 'border-slate-200'
      )}
    >
      {isHardStop && (
        <div className="flex items-center gap-2 border-b border-red-200 bg-red-50 px-4 py-2.5">
          <ShieldAlert className="h-4 w-4 text-red-600" />
          <span className="text-sm font-semibold text-red-700">
            Potential Safety Hard Stop — Human Review Required
          </span>
        </div>
      )}
      {hasSecurityWarning && !isHardStop && (
        <div className="flex items-center gap-2 border-b border-amber-200 bg-amber-50 px-4 py-2.5">
          <AlertTriangle className="h-4 w-4 text-amber-600" />
          <span className="text-sm font-semibold text-amber-700">
            Suspicious document instructions detected
          </span>
        </div>
      )}

      <div className="px-5 py-4">
        <div className="flex items-start justify-between">
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2">
              <h3 className="truncate text-sm font-semibold text-slate-900">
                {record.source.filename}
              </h3>
              <Badge variant="info">{formatDocumentType(record.document_type)}</Badge>
              {record.review.human_reviewed && (
                <Badge variant="success">
                  <CheckCircle2 className="mr-1 h-3 w-3" />
                  Reviewed
                </Badge>
              )}
            </div>
            <p className="mt-1 text-xs text-slate-500">
              Confidence: {formatConfidence(record.confidence.overall)}
              {record.confidence.low_confidence_fields.length > 0 && (
                <span className="text-amber-600">
                  {' '}· Low confidence: {record.confidence.low_confidence_fields.join(', ')}
                </span>
              )}
            </p>
          </div>
          {record.review.required && !record.review.human_reviewed && (
            <Badge variant="warning">
              <Eye className="mr-1 h-3 w-3" />
              Review Required
            </Badge>
          )}
        </div>

        {record.review.reasons.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1.5">
            {record.review.reasons.map((reason) => (
              <span
                key={reason}
                className="inline-flex items-center gap-1 rounded-md bg-amber-50 px-2 py-0.5 text-xs text-amber-700"
              >
                <FileWarning className="h-3 w-3" />
                {reason}
              </span>
            ))}
          </div>
        )}

        {record.risk.category && (
          <div className="mt-2 flex items-center gap-2">
            <span className="text-xs font-medium text-slate-500">Risk:</span>
            <Badge variant={isHardStop ? 'danger' : 'warning'}>
              {formatRiskCategory(record.risk.category)}
            </Badge>
          </div>
        )}

        {hasSecurityWarning && (
          <div className="mt-2 space-y-1">
            {record.security.prompt_injection_candidate && (
              <div className="flex items-center gap-1.5 text-xs text-amber-700">
                <Lock className="h-3 w-3" />
                Prompt injection candidate detected
              </div>
            )}
            {record.security.prohibited_safety_language && (
              <div className="flex items-center gap-1.5 text-xs text-amber-700">
                <AlertTriangle className="h-3 w-3" />
                Prohibited safety language detected
              </div>
            )}
          </div>
        )}

        <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
          <Input
            label="Property Name"
            value={propertyName}
            onChange={(e) => setPropertyName(e.target.value)}
            placeholder="—"
          />
          <Input
            label="Unit Number"
            value={unitNumber}
            onChange={(e) => setUnitNumber(e.target.value)}
            placeholder="—"
          />
          <Input
            label="Vendor Name"
            value={vendorName}
            onChange={(e) => setVendorName(e.target.value)}
            placeholder="—"
          />
          <Select
            label="Maintenance Category"
            value={maintenanceCategory}
            onChange={(e) => setMaintenanceCategory(e.target.value)}
          >
            <option value="">—</option>
            {MAINTENANCE_CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {formatMaintenanceCategory(cat)}
              </option>
            ))}
          </Select>
          <Input
            label="Estimated Cost"
            type="number"
            value={estimatedCost}
            onChange={(e) => setEstimatedCost(e.target.value)}
            placeholder="—"
            min="0"
            step="0.01"
          />
          <Input
            label="Invoice Amount"
            type="number"
            value={invoiceAmount}
            onChange={(e) => setInvoiceAmount(e.target.value)}
            placeholder="—"
            min="0"
            step="0.01"
          />
        </div>

        <div className="mt-3">
          <Textarea
            label="Description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="—"
            rows={3}
          />
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-4 text-xs text-slate-500">
          {record.financial.estimated_cost !== null && (
            <span>Est. Cost: {formatCurrency(record.financial.estimated_cost)}</span>
          )}
          {record.financial.invoice_amount !== null && (
            <span>Invoice: {formatCurrency(record.financial.invoice_amount)}</span>
          )}
          {record.source_pages.length > 0 && (
            <span>Source pages: {record.source_pages.join(', ')}</span>
          )}
        </div>

        <div className="mt-4 flex items-center gap-2">
          <Button
            size="sm"
            onClick={handleSave}
            disabled={isSaving || isMarkingReviewed}
          >
            {isSaving ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Save className="h-4 w-4" />
            )}
            Save Corrections
          </Button>
          <Button
            size="sm"
            variant="outline"
            onClick={() => onMarkReviewed(record.document_id)}
            disabled={isSaving || isMarkingReviewed || record.review.human_reviewed}
          >
            {isMarkingReviewed ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <CheckCircle2 className="h-4 w-4" />
            )}
            Mark Reviewed
          </Button>
        </div>
      </div>
    </div>
  );
}
