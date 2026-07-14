const demoQuestions = [
  "我的订单1001到哪了？",
  "这个订单物流怎么样？",
  "7天无理由退货吗？",
  "我想开发票",
  "帮我查一下订单1002的物流状态",
  "帮我分析一下最近的客服流水数据",
  "导出最近的会话记录",
];

type Props = {
  onQuickSend: (text: string) => void;
};

export function QuickActions({ onQuickSend }: Props) {
  return (
    <section className="quick-actions">
      {demoQuestions.map((question) => (
        <button key={question} onClick={() => onQuickSend(question)} type="button">
          {question}
        </button>
      ))}
    </section>
  );
}
