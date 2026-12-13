// money arrives from the backend as whole paise; these turn it into text and back

const rupees = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });

// 10000000 -> "₹1,00,000.00", with indian grouping like the backend's messages
export function formatRupees(paise: number): string {
  return rupees.format(paise / 100);
}

// "900.50" -> 90050; null when the text isn't a positive amount with at most 2 decimals
export function rupeesToPaise(text: string): number | null {
  const clean = text.trim().replace(/,/g, "");
  if (!/^\d+(\.\d{1,2})?$/.test(clean)) return null;
  const [whole, fraction = ""] = clean.split(".");
  // string maths, not 900.5 * 100, which can give 90049.99999 (doc 1 section 8)
  return Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
}

// 90050 -> "900.50", for putting an amount back into a text box
export function paiseToInput(paise: number): string {
  return (paise / 100).toFixed(2);
}

// basis points <-> the percent typed in a box: 3333 <-> "33.33"
// the same maths as rupees to paise: 33.33% is 3333 basis points, like ₹33.33 is 3333 paise
export const percentToBasisPoints = rupeesToPaise;

export function basisPointsToInput(points: number): string {
  return (points / 100).toFixed(2).replace(/\.00$/, "");
}
