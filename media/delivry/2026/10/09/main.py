from kivy.app import App
from kivy.lang import Builder
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.properties import ListProperty, StringProperty
from functools import partial
import random



class MainBoxLayout(BoxLayout):
     def __init__(self, update_line, index, **kwargs):
         super().__init__(**kwargs)
         self.update_line = update_line
         self.index = index
            
         if index == 0:
            for i in range(1, 4):
                btn = ButtonX(self.update_line, i)
                self.add_widget(btn)
                 
         elif index == 1:
            for i in range(4, 7):
                btn = ButtonX(self.update_line, i)
                self.add_widget(btn)
                    
         elif index == 2:
            for i in range(7, 10):
                btn = ButtonX(self.update_line, i)     
                self.add_widget(btn)
          
             
 

class ButtonX(Button):
    def __init__(self, update_line, index, **kwargs):
        super().__init__(**kwargs)
        #self.background_color = (1, 0, 0, 1)
        self.font_size = 100
        self.update_line = update_line
        self.index = index
        self.bind(on_press=partial(self.update_line, index))
        self.background_normal = "images/play_button_normal"
        #self.text = str(index-1)
    
    



class MainWidget(BoxLayout):
     boards = ListProperty(["", "", "",
     "", "", "", "", "", "",])
     lines = ListProperty([
             [0, 1, 2],
             [3, 4, 5],
             [6, 7, 8],
             [0, 3, 6],
             [1, 4, 7],
             [2, 5, 8],
             [0, 4, 8],
             [2, 4, 6],
             ])
              
     tour = StringProperty(random.choice(["X", "O"]))
    
     def __init__(self, **kwargs):
         super().__init__(**kwargs)
         self.orientation = "vertical"
         self.label = Label()
         self.label.text = "Tour de " + self.tour
         self.add_widget(self.label)
         self.winner = ""     
         self.boxs = []
    
        
         for i in range(0, 3):
            box = MainBoxLayout(self.update_line, i)
            self.boxs.append(box)
            box.padding = 10
            box.spacing = 10
            self.add_widget(box)
            
         
   
     def update_line(self, index, instance):
         if self.tour == "X":
            self.boards[index-1] = "X"
            instance.text = "X"
            if self.get_win_or_lose() is not None:
               win_or_lose = self.get_win_or_lose()
               self.label.text = win_or_lose + " gagne"
               return
         
            self.tour = "O"
            self.label.text = "Tour de " + self.tour
            instance.disabled = True
            
         elif self.tour == "O":
            self.boards[index-1] = "O"
            instance.text = "O"
            if self.get_win_or_lose() is not None:
                win_or_lose = self.get_win_or_lose()
                self.label.text = win_or_lose + " gagne"
                return
               
            self.tour = "X"
            self.label.text = "Tour de " + self.tour
            instance.disabled = True
            
            
   
         
         
         
         
     def get_win_or_lose(self):
         for line in self.lines:
             a, b, c = line
             
             if self.boards[a] and self.boards[a] == self.boards[b] and self.boards[a] == self.boards[c]:
                  self.winner = self.boards[a]
                  return self.boards[a]
         return None

         
         
     

class Main(App):
     def build(self):
         #Builder.load_string(kv)
         
         return MainWidget()
    
    
    
Main().run()