from flask import Flask, request, jsonify, render_template_string
from scoreboard import ScoreBoard
import random

app = Flask(__name__)
scoreboard = ScoreBoard()


def dice_state():
    return [random.randint(1, 6) for _ in range(5)]


@app.route("/")
def index():
    return render_template_string(
        HTML_TEMPLATE,
        scores={k: (v or "-") for k, v in scoreboard.scores.items()},
        bonus=scoreboard.bonus,
        total=scoreboard.total(),
        cats=[
            "ones",
            "twos",
            "threes",
            "fours",
            "fives",
            "sixes",
            "three_kind",
            "four_kind",
            "full_house",
            "small_straight",
            "large_straight",
            "yahtzee",
            "chance",
        ],
    )

    return render_template_string(
        HTML_TEMPLATE,
        dice_html=dice_html,  # ← INGEN |safe här!
        scores=scores_display,
        bonus=scoreboard.bonus,
        total=scoreboard.total(),
        cats=cats,
    )


@app.route("/api/scores")
def api_scores():
    return jsonify(
        {
            "scores": {k: (v or 0) for k, v in scoreboard.scores.items()},
            "bonus": scoreboard.bonus,
            "total": scoreboard.total(),
        }
    )


@app.route("/score/<category>", methods=["POST"])
def score(category):
    data = request.get_json() or {}
    dice_values = data.get("dice", [1, 1, 1, 1, 1])
    print(f"DEBUG {category}: {dice_values} = {sum(dice_values)} poäng")

    score_value = scoreboard.calculate(category, dice_values)
    return jsonify({"score": score_value, "total": scoreboard.total()})


@app.route("/reset", methods=["POST"])
def reset():
    global scoreboard
    scoreboard = ScoreBoard()  # Ny tom ScoreBoard
    print("Scoreboard nollställd!")
    return jsonify({"status": "reset complete"})


HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Yahtzee</title>
    <style>
        body { font-family: Arial; max-width: 900px; margin: 20px auto; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ccc; padding: 8px; }
        th { background: #4CAF50; color: white; }
        .die { display: inline-block; width: 60px; height: 60px; margin: 5px; 
               background: #f0f0f0; border: 2px solid #ddd; text-align: center; 
               line-height: 60px; font-size: 24px; cursor: pointer; }
        .die.held { background: #90EE90; border-color: #4CAF50; }
        button { padding: 10px 20px; margin: 5px; background: #2196F3; color: white; border: none; cursor: pointer; }
        .used { background: #ffebee; }
        .score { font-weight: bold; }
    </style>
</head>
<body>
    <h1>🎲 Yahtzee Scoreboard</h1>
    
    <div id="dice">
        {{ dice_html }}
        <br>
        <button onclick="rollDice()">Kasta tärningar</button>
        <button onclick="newGame()">Nytt spel</button>
    </div>

<div id="dice">
    <span class="die" id="die0" onclick="toggleHold(0)">1</span>
    <span class="die" id="die1" onclick="toggleHold(1)">2</span>
    <span class="die" id="die2" onclick="toggleHold(2)">3</span>
    <span class="die" id="die3" onclick="toggleHold(3)">4</span>
    <span class="die" id="die4" onclick="toggleHold(4)">5</span>
    <br>
    
</div>

    <table>
        <tr><th>Kategori</th><th>Poäng</th></tr>
        {% for cat in cats %}
        <tr>
            <td class="category {{ 'used' if scores[cat] != '-' else '' }}" 
                onclick="scoreCategory('{{ cat }}')">{{ cat.replace('_', ' ').title() }}</td>
            <td class="score">{{ scores[cat] }}</td>
        </tr>
        {% endfor %}
        <tr><td>Bonus</td><td id="bonus">{{ bonus }}</td></tr>
        <tr><td><strong>TOTAL</strong></td><td id="total" class="score">{{ total }}</td></tr>
    </table>

    <script>
console.log("JS laddas...");  // Test 1

let dice = [1,2,3,4,5];
let held = [false,false,false,false,false];

function rollDice() {
    console.log("Kasta klickad!");  // Test 2
    for(let i = 0; i < 5; i++) {
        if(!held[i]) {
            dice[i] = Math.floor(Math.random()*6)+1;
            document.getElementById('die'+i).textContent = dice[i];
        }
    }
    updateScoreboard();
}

function toggleHold(i) {
    held[i] = !held[i];
    document.getElementById('die'+i).className = held[i] ? 'die held' : 'die';
}

function scoreCategory(cat) {
    console.log("Score:", cat, dice);
    fetch('/score/' + cat, {
        method: 'POST',
        body: JSON.stringify({dice: dice}),
        headers: {'Content-Type': 'application/json'}
    }).then(r=>r.json()).then(data=>updateScoreboard());
}

function updateScoreboard() {
    fetch('/api/scores').then(r=>r.json()).then(data=>{
        // Uppdatera alla rader
        ['ones','twos','threes','fours','fives','sixes','three_kind','four_kind','full_house','small_straight','large_straight','yahtzee','chance'].forEach(cat=>{
            let cell = document.querySelector(`[onclick="scoreCategory('${cat}')"]`);
            if(cell) cell.parentNode.cells[1].textContent = data.scores[cat] ?? '-';
        });
        document.getElementById('bonus').textContent = data.bonus;
        document.getElementById('total').textContent = data.total;
    });
}

console.log("JS klar!");

function newGame() {
    console.log("Ny spel klickad!");
    location.reload();  // Laddar om sidan (nollställer allt)
}
function toggleHold(i) {
    held[i] = !held[i];
    let die = document.getElementById('die'+i);
    die.className = held[i] ? 'die held' : 'die';
    console.log("Tärning " + i + " hålls: " + held[i]);
}
function newGame() {
    console.log("Nytt spel startar...");
    fetch('/reset', {method: 'POST'})
        .then(response => response.json())
        .then(data => {
            console.log("Spel nollställt!");
            location.reload();  // Ladda om sidan
        });
}

</script>



</body>
</html>
"""

if __name__ == "__main__":
    app.run(debug=True)
