const demoQuestions = [
  "我收到的衣服和图片颜色差太多了，能退货吗？",
  "退款都5天了还没到账，到底要等多久？",
  "你们包邮门槛是多少？新疆能发货吗？",
  "我是金卡会员，有折扣吗？积分怎么用？",
  "怎么取消订单？我刚刚下错了",
  "我要投诉！快递把我的包裹摔坏了",
  "618有什么优惠？跨店满减怎么算？",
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
