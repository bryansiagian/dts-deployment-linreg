import { readFile, writeFile } from "node:fs/promises";

const datasetUrl = "https://raw.githubusercontent.com/stedy/Machine-Learning-with-R-datasets/ff933238d9c30da179b7e3ad4b6ca938d67efc53/insurance.csv";

const seed = 42;
const alpha = 1;
const featureNames = ["intercept", "age_scaled", "age_squared", "male", "smoker", "age_x_smoker"];

function features(age, sex, smoker) {
  const ageScaled = (age - 40) / 20;
  const smoking = Number(smoker === "yes");
  return [1, ageScaled, ageScaled ** 2, Number(sex === "male"), smoking, ageScaled * smoking];
}

function shuffle(rows) {
  let state = seed;
  for (let index = rows.length - 1; index > 0; index--) {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0;
    const other = Math.floor((state / 2 ** 32) * (index + 1));
    [rows[index], rows[other]] = [rows[other], rows[index]];
  }
}

function fit(rows, size, penalty) {
  const system = Array.from({ length: size }, () => Array(size + 1).fill(0));
  for (const { input, charges } of rows) {
    for (let row = 0; row < size; row++) {
      for (let col = 0; col < size; col++) {
        system[row][col] += input[row] * input[col];
      }
      system[row][size] += input[row] * charges;
    }
  }
  for (let index = 1; index < size; index++) {
    system[index][index] += penalty;
  }

  // Solve the ridge normal equations using elimination with partial pivoting.
  for (let col = 0; col < size; col++) {
    let pivot = col;
    for (let row = col + 1; row < size; row++) {
      if (Math.abs(system[row][col]) > Math.abs(system[pivot][col])) pivot = row;
    }
    if (Math.abs(system[pivot][col]) < 1e-12) throw new Error("Singular feature matrix");
    [system[col], system[pivot]] = [system[pivot], system[col]];
    const divisor = system[col][col];
    for (let index = col; index <= size; index++) system[col][index] /= divisor;
    for (let row = 0; row < size; row++) {
      if (row === col) continue;
      const factor = system[row][col];
      for (let index = col; index <= size; index++) {
        system[row][index] -= factor * system[col][index];
      }
    }
  }
  return system.map(row => row[size]);
}

function estimate(input, coefficients) {
  return Math.max(0, coefficients.reduce((total, weight, index) => total + weight * input[index], 0));
}

function evaluate(rows, coefficients) {
  const mean = rows.reduce((total, row) => total + row.charges, 0) / rows.length;
  let absoluteError = 0;
  let squaredError = 0;
  let totalSquares = 0;
  for (const { input, charges } of rows) {
    const error = estimate(input, coefficients) - charges;
    absoluteError += Math.abs(error);
    squaredError += error ** 2;
    totalSquares += (charges - mean) ** 2;
  }
  return {
    mae_usd: absoluteError / rows.length,
    rmse_usd: Math.sqrt(squaredError / rows.length),
    r2: 1 - squaredError / totalSquares,
  };
}

function train(csv, source) {
  const [header, ...records] = csv.trim().split(/\r?\n/);
  if (header !== "age,sex,bmi,children,smoker,region,charges") {
    throw new Error("Unexpected insurance.csv columns");
  }
  const rows = [...new Set(records)].map(record => {
    const [ageText, sex, , , smoker, , chargesText] = record.split(",");
    const age = Number(ageText);
    const charges = Number(chargesText);
    if (!Number.isInteger(age) || age < 1 || age > 120 || !["female", "male"].includes(sex)
        || !["no", "yes"].includes(smoker) || !chargesText || !Number.isFinite(charges) || charges < 0) {
      throw new Error("Invalid insurance record");
    }
    return { age, input: features(age, sex, smoker), charges };
  });
  shuffle(rows);
  const testCount = Math.ceil(rows.length * 0.2);
  const testRows = rows.slice(0, testCount);
  const trainRows = rows.slice(testCount);
  const coefficients = fit(trainRows, featureNames.length, alpha);
  return {
    schema_version: 1,
    model: "ridge_regression",
    source,
    features: featureNames,
    coefficients,
    age_range: [Math.min(...trainRows.map(row => row.age)), Math.max(...trainRows.map(row => row.age))],
    training: { seed, alpha, rows: trainRows.length, test_rows: testRows.length, duplicates_removed: records.length - rows.length },
    holdout: evaluate(testRows, coefficients),
  };
}

async function main() {
  const localPath = process.argv[2];
  let csv;
  if (localPath) {
    csv = await readFile(localPath, "utf8");
  } else {
    const response = await fetch(datasetUrl);
    if (!response.ok) throw new Error("Dataset download failed: HTTP " + response.status);
    csv = await response.text();
  }
  const artifact = train(csv, localPath ? "local insurance CSV" : datasetUrl);
  await writeFile(new URL("../model.json", import.meta.url), JSON.stringify(artifact, null, 2) + "\n");
  console.log(artifact.training, artifact.holdout);
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
