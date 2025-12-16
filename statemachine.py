class StateMachine:
    def initiate(self, initialState):
        self.currentState = initialState
        self.currentState.onEnter()

    def update(self):
        self.currentState.onUpdate()

    def changeState(self, newState):
        self.currentState.onExit()
        self.currentState = newState
        self.currentState.onEnter()



class State:
    def __init__(self, character, stateMachine):
        self.character = character
        self.stateMachine = stateMachine

    def onEnter():
        pass

    def onUpdate(self):
        pass

    def onExit():
        pass