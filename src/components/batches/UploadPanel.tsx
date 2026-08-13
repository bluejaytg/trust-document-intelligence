import { useState, useCallback, useRef } from 'react';
import { Upload, FileText, X, AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';
import { uploadService } from '@/services/uploadService';
import { validatePdfFile } from '@/lib/validation';
import { cn } from '@/lib/utils';
import { Button } from '@/components/common/Button';

interface UploadItem {
  file: File;
  status: 'pending' | 'uploading' | 'done' | 'error';
  error?: string;
  progress: number;
}

interface UploadPanelProps {
  batchId: string;
  onUploadComplete: () => void;
}

export function UploadPanel({ batchId, onUploadComplete }: UploadPanelProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [items, setItems] = useState<UploadItem[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);

  const addFiles = useCallback((files: FileList | File[]) => {
    const fileArray = Array.from(files);
    const newItems: UploadItem[] = fileArray.map((file) => {
      const error = validatePdfFile(file);
      return {
        file,
        status: error ? 'error' : 'pending',
        error: error ?? undefined,
        progress: 0,
      };
    });
    setItems((prev) => [...prev, ...newItems]);
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      addFiles(e.dataTransfer.files);
    },
    [addFiles]
  );

  const uploadFile = useCallback(
    async (item: UploadItem, index: number) => {
      setItems((prev) =>
        prev.map((it, i) => (i === index ? { ...it, status: 'uploading', progress: 10 } : it))
      );
      try {
        await uploadService.upload(batchId, item.file, (percent) => {
          setItems((prev) =>
            prev.map((it, i) => (i === index ? { ...it, progress: percent } : it))
          );
        });
        setItems((prev) =>
          prev.map((it, i) =>
            i === index ? { ...it, status: 'done', progress: 100 } : it
          )
        );
        onUploadComplete();
      } catch (err) {
        const message = err instanceof Error ? err.message : 'Upload failed';
        setItems((prev) =>
          prev.map((it, i) =>
            i === index ? { ...it, status: 'error', error: message } : it
          )
        );
      }
    },
    [batchId, onUploadComplete]
  );

  const uploadAll = useCallback(async () => {
    for (let i = 0; i < items.length; i++) {
      if (items[i].status === 'pending') {
        await uploadFile(items[i], i);
      }
    }
  }, [items, uploadFile]);

  const removeItem = useCallback((index: number) => {
    setItems((prev) => prev.filter((_, i) => i !== index));
  }, []);

  const retryItem = useCallback(
    (index: number) => {
      uploadFile(items[index], index);
    },
    [items, uploadFile]
  );

  const hasPending = items.some((it) => it.status === 'pending');
  const hasUploading = items.some((it) => it.status === 'uploading');

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className={cn(
          'flex flex-col items-center justify-center rounded-lg border-2 border-dashed px-6 py-8 text-center transition-colors',
          isDragging ? 'border-blue-400 bg-blue-50' : 'border-slate-300 bg-slate-50'
        )}
      >
        <Upload className="h-8 w-8 text-slate-400" />
        <p className="mt-2 text-sm font-medium text-slate-700">
          Drag and drop PDF files here
        </p>
        <p className="mt-1 text-xs text-slate-500">
          or click to browse — up to 20 PDFs, 10 MB each
        </p>
        <Button
          variant="outline"
          size="sm"
          className="mt-3"
          onClick={() => inputRef.current?.click()}
        >
          <FileText className="h-4 w-4" />
          Browse Files
        </Button>
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          multiple
          className="hidden"
          onChange={(e) => {
            if (e.target.files) addFiles(e.target.files);
            e.target.value = '';
          }}
        />
      </div>

      {items.length > 0 && (
        <div className="mt-4">
          <div className="mb-3 flex items-center justify-between">
            <p className="text-sm font-medium text-slate-700">
              {items.length} file{items.length !== 1 ? 's' : ''} queued
            </p>
            {hasPending && (
              <Button
                size="sm"
                onClick={uploadAll}
                disabled={hasUploading}
              >
                {hasUploading ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Upload className="h-4 w-4" />
                )}
                Upload All
              </Button>
            )}
          </div>
          <div className="space-y-2">
            {items.map((item, index) => (
              <div
                key={`${item.file.name}-${index}`}
                className="flex items-center gap-3 rounded-md border border-slate-200 bg-white px-3 py-2"
              >
                <FileText className="h-4 w-4 flex-shrink-0 text-slate-400" />
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium text-slate-700">
                    {item.file.name}
                  </p>
                  <p className="text-xs text-slate-500">
                    {(item.file.size / 1024 / 1024).toFixed(2)} MB
                    {item.status === 'uploading' && ` · ${item.progress}%`}
                    {item.status === 'error' && ` · ${item.error}`}
                  </p>
                  {item.status === 'uploading' && (
                    <div className="mt-1 h-1 w-full overflow-hidden rounded-full bg-slate-200">
                      <div
                        className="h-full bg-blue-600 transition-all"
                        style={{ width: `${item.progress}%` }}
                      />
                    </div>
                  )}
                </div>
                <div className="flex-shrink-0">
                  {item.status === 'pending' && (
                    <button
                      onClick={() => removeItem(index)}
                      className="rounded p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  )}
                  {item.status === 'uploading' && (
                    <Loader2 className="h-4 w-4 animate-spin text-blue-600" />
                  )}
                  {item.status === 'done' && (
                    <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  )}
                  {item.status === 'error' && (
                    <button
                      onClick={() => retryItem(index)}
                      className="flex items-center gap-1 rounded p-1 text-red-500 hover:bg-red-50"
                    >
                      <AlertCircle className="h-4 w-4" />
                      <span className="text-xs font-medium">Retry</span>
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
