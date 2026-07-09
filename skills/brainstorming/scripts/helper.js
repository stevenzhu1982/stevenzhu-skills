// Brainstorming helper utilities
function createOption(name, pitch, pros, cons, effort, risk) {
  return { name, pitch, pros, cons, effort, risk };
}

function renderOptions(options) {
  return options.map((opt, i) => 
    <div class=\"option\">
      <h3>Option : </h3>
      <p><strong>Pitch:</strong> </p>
      <p class=\"pros\"><strong>Pros:</strong> </p>
      <p class=\"cons\"><strong>Cons:</strong> </p>
      <p><strong>Effort:</strong>  | <strong>Risk:</strong> </p>
    </div>
  ).join('');
}
