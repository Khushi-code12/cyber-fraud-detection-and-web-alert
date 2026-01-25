'use client';

export default function Badge({ level, children, type = "risk" }) {
  const riskVariants = {
    Safe: { bg: 'rgba(0, 208, 132, 0.15)', color: 'var(--success)', emoji: '✅' },
    Suspicious: { bg: 'rgba(255, 165, 2, 0.15)', color: 'var(--warning)', emoji: '⚠️' },
    'High Risk': { bg: 'rgba(255, 51, 51, 0.15)', color: 'var(--error)', emoji: '🚫' },
  };

  const trustVariants = {
    Trusted: { bg: 'rgba(0, 208, 132, 0.15)', color: 'var(--success)', emoji: '✅' },
    Suspicious: { bg: 'rgba(255, 165, 2, 0.15)', color: 'var(--warning)', emoji: '⚠️' },
    Fraud: { bg: 'rgba(255, 51, 51, 0.15)', color: 'var(--error)', emoji: '🚫' },
    Verified: { bg: 'rgba(255, 51, 51, 0.15)', color: 'var(--error)', emoji: '🔴' },
  };

  const variants = type === "trust" ? trustVariants : riskVariants;
  const style = variants[level] || variants.Safe;

  return (
    <span
      className="badge"
      style={{
        display: 'inline-block',
        padding: '6px 12px',
        borderRadius: 999,
        fontWeight: 700,
        fontSize: 12,
        background: style.bg,
        color: style.color,
      }}
    >
      {style.emoji} {children || level}
    </span>
  );
}
