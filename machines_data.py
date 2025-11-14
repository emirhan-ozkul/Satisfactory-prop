from dataclasses import dataclass

@dataclass
class Machine:
    name: str
    ore_sort: str
    inputs: list
    outputs: list
    craft_time: float
    categories: list

machines = [
    {
        "name": "Assembler",
        "category": "Üreticiler",
        "description": "İki girdi ile kompleks ürünler üretir.",
        "recipes": {
            "Modüler Çerçeve": ["Reinforced Iron Plate", "Iron Rod"],
            "Rotor": ["Iron Rod", "Screw"],
            "Adhered Iron Plate": ["Iron Plate", "Rubber"],
            "Alclad Aluminum Sheet": ["Aluminum Ingot", "Copper Ingot"],
            "Alclad Casing": ["Aluminum Ingot", "Copper Ingot"],
            "Black Powder": ["Coal", "Sulfur"],
            "Silica" : ["Raw Quartz", "Limestone"],
            "Cirtuit Board": ["Copper Sheet", "Plastic"],
            "Motor": ["Rotor", "Stator"],
            "Stator": ["Steel Pipe", "Wire"],
            "Rotor": ["Iron Rod", "Screw"],
            "Modular Frame": ["Reinforced Iron Plate", "Iron Rod"]
        },
        "image_path": "icons/Assembler.png"
    },
    {
        "name": "Conveyor Belts",
        "category": "Lojistik",
        "description": "Malzemeleri taşımak için kullanılır.",
        "recipes": {
            "Convenyor Belt Mk.1" : ["Iron Plate 1x"],
            "Convenyor Belt Mk.2" : ["Reinforced Iron Plate 1x"],
            "Convenyor Belt Mk.3" : ["Steel Beam 1x"],
            "Convenyor Belt Mk.4" : ["Encased Industrial Beam 1x"],
            "Convenyor Belt Mk.5" : ["Alclad Aluminum Sheet 1x"],
            "Convenyor Belt Mk.6" : ["Ficsite Trigon 1x", "Time Crystal 1x"]
        },
        "image_path": "images/conveyor.png"
    },
    {
        "name": "Conveyor Belts",
        "category": "Lojistik",
        "description": "Malzemeleri taşımak için kullanılır.",
        "recipes": {
            "Convenyor Belt Mk.1" : ["Iron Plate 1x"]
            
        },
        "image_path": "images/conveyor.png"
    },
]
