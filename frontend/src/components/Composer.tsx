type Props = {
  value: string;
  loading: boolean;
  onChange: (value: string) => void;
  onSubmit: () => void;
};

export function Composer({ value, loading, onChange, onSubmit }: Props) {
  return (
    <form
      className="composer"
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit();
      }}
    >
      <input
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="输入你的问题，例如：我的订单1001到哪了？"
      />
      <button type="submit" disabled={loading}>
        {loading ? "发送中..." : "发送"}
      </button>
    </form>
  );
}
