export function validatePdfFile(file: File): string | null {
  if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
    return 'Only PDF files are accepted.';
  }
  const MAX_SIZE = 10 * 1024 * 1024;
  if (file.size > MAX_SIZE) {
    return 'File exceeds 10 MB maximum size.';
  }
  if (file.size === 0) {
    return 'File is empty.';
  }
  return null;
}

export function validateBatchFiles(files: File[]): { valid: File[]; errors: string[] } {
  const valid: File[] = [];
  const errors: string[] = [];

  if (files.length === 0) {
    errors.push('No files selected.');
    return { valid, errors };
  }

  if (files.length > 20) {
    errors.push('A maximum of 20 PDFs per batch is allowed.');
  }

  for (const file of files) {
    const error = validatePdfFile(file);
    if (error) {
      errors.push(`${file.name}: ${error}`);
    } else {
      valid.push(file);
    }
  }

  return { valid: valid.slice(0, 20), errors };
}
