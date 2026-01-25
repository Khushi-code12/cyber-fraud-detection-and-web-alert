'use client';

export default function Alert({ type = 'info', children }) {
  const variants = {
    success: { bg: 'rgba(0, 208, 132, 0.15)', border: '#00d084', color: '#00d084', icon: '✓' },
    error: { bg: 'rgba(255, 51, 51, 0.15)', border: '#ff3333', color: '#ff3333', icon: '✕' },
    warning: { bg: 'rgba(255, 165, 2, 0.15)', border: '#ffa502', color: '#ffa502', icon: '!' },
    info: { bg: 'rgba(0, 212, 255, 0.15)', border: '#00d4ff', color: '#00d4ff', icon: 'ℹ' },
  };

  const style = variants[type] || variants.info;

  return (
    <div
      style={{
        marginTop: 12,
        padding: '12px 14px',
        borderRadius: 8,
        background: style.bg,
        border: `1px solid ${style.border}`,
        color: style.color,
        display: 'flex',
        gap: 10,
        fontSize: 13,
        animation: 'slideIn 0.3s ease',
      }}
    >
      <span style={{ fontWeight: 'bold' }}>{style.icon}</span>
      <div>{children}</div>
    </div>
  );
}
