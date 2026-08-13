import { describe, it, expect } from 'vitest';
import { validatePdfFile, validateBatchFiles } from '@/lib/validation';

describe('PDF validation', () => {
  it('accepts valid PDF files', () => {
    const file = new File(['test content'], 'invoice.pdf', { type: 'application/pdf' });
    expect(validatePdfFile(file)).toBeNull();
  });

  it('accepts PDF by extension even without mime type', () => {
    const file = new File(['test content'], 'report.pdf', { type: '' });
    expect(validatePdfFile(file)).toBeNull();
  });

  it('rejects non-PDF files', () => {
    const file = new File(['test content'], 'document.docx', {
      type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    });
    expect(validatePdfFile(file)).toBe('Only PDF files are accepted.');
  });

  it('rejects files over 10 MB', () => {
    const content = new Uint8Array(11 * 1024 * 1024);
    const file = new File([content], 'large.pdf', { type: 'application/pdf' });
    expect(validatePdfFile(file)).toBe('File exceeds 10 MB maximum size.');
  });

  it('rejects empty files', () => {
    const file = new File([], 'empty.pdf', { type: 'application/pdf' });
    expect(validatePdfFile(file)).toBe('File is empty.');
  });
});

describe('batch file validation', () => {
  it('returns errors for no files', () => {
    const result = validateBatchFiles([]);
    expect(result.valid).toHaveLength(0);
    expect(result.errors).toContain('No files selected.');
  });

  it('accepts valid PDFs up to 20', () => {
    const files = Array.from({ length: 5 }, (_, i) =>
      new File(['content'], `file${i}.pdf`, { type: 'application/pdf' })
    );
    const result = validateBatchFiles(files);
    expect(result.valid).toHaveLength(5);
    expect(result.errors).toHaveLength(0);
  });

  it('limits to 20 files', () => {
    const files = Array.from({ length: 25 }, (_, i) =>
      new File(['content'], `file${i}.pdf`, { type: 'application/pdf' })
    );
    const result = validateBatchFiles(files);
    expect(result.valid).toHaveLength(20);
    expect(result.errors.length).toBeGreaterThan(0);
  });
});
