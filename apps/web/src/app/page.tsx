const steps = [
  {
    title: "Check the vendor",
    text: "Look up an Instagram, Facebook or WhatsApp seller before you pay.",
  },
  {
    title: "Save the promise",
    text: "Keep a copy of the photos, price and description that cannot be edited later.",
  },
  {
    title: "Pay when it is right",
    text: "The vendor is paid after you have received the item and checked it.",
  },
];

export default function HomePage() {
  return (
    <>
      <h1>Get what you actually ordered.</h1>
      <p className="lead">
        SafeBuy GH is being built to protect people in Ghana who buy from social media vendors.
      </p>
      <ol className="steps">
        {steps.map((step) => (
          <li key={step.title}>
            <h2>{step.title}</h2>
            <p>{step.text}</p>
          </li>
        ))}
      </ol>
      <p className="notice">
        This is an early development version. None of these features work yet, and it cannot take
        payments.
      </p>
    </>
  );
}
