'use client';

export default function FormField({
  label,
  type = 'text',
  placeholder,
  value,
  onChange,
  error,
  required = false,
  ...props
}) {
  return (
    <div style={{ marginBottom: 16 }}>
      {label && (
        <label style={{ display: 'block', marginBottom: 6, fontSize: 13, color: 'var(--muted)', fontWeight: 500 }}>
          {label} {required && <span style={{ color: 'var(--orange)' }}>*</span>}
        </label>
      )}
      <input
        className={`input ${error ? 'error' : ''}`}
        type={type}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        style={{
          borderColor: error ? 'var(--error)' : undefined,
        }}
        {...props}
      />
      {error && (
        <div style={{ marginTop: 6, fontSize: 12, color: 'var(--error)' }}>
          {error}
        </div>
      )}
    </div>
  );
}
