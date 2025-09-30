#Main file responsible for user input and displaying the current game state object.
import pygame
import Chessengine
#from Python import Chessengine
#initialize the global variables
pygame.init()
Width=Height=512
Dimension=8
SqSize=Height//Dimension
Max_FPS=15
Images ={}              #dictionary to store images of pieces
#Initialize the global declaration of Images which would be called exactly once in the main function
def loadImages():
    pieces=["wK","wQ","wB","wN","wR","wp","bK","bQ","bB","bN","bR","bp"]
    for piece in pieces:
        Images[piece] = pygame.transform.scale(pygame.image.load("chess_pieces/" + piece + ".png"),(SqSize, SqSize))
        #we can access the images using Images["wK"] as in a dictionary.
#Main function which will handle user input and update the graphics
def main():
    screen=pygame.display.set_mode((Width,Height))
    clock=pygame.time.Clock()
    screen.fill(pygame.Color("white"))
    gs=Chessengine.GameState() #creating an object of the GameState class and calling the constructor
    validMoves=gs.getValidMoves() #get all the valid moves for the current player

    moveMade=False
    loadImages()            # called only once
    running=True
    sqSelected=()           #no square is selected, keep track of the last click
    playerClicks=[]        #keep track of the player clicks, two tuples [(a,b),(c,d)]
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                location = pygame.mouse.get_pos()       #(x.y) coordinates of the mouse click
                col = location[0] // SqSize
                row = location[1] // SqSize
                if sqSelected == (row, col): #if the same square is clicked again,unwanted event
                    sqSelected = ()     #deselect the square
                    playerClicks = []   #reset the player clicks
                else:
                    sqSelected = (row,col)
                    playerClicks.append(sqSelected)
                if len(playerClicks) == 2: 
                    #now we have two clicks, we can make a move
                    move=Chessengine.Move(playerClicks[0], playerClicks[1], gs.board,gs.enPassantPossible) #create a move object
                    print(move.getNotation()) #print the notation of the move
                    for i in range(len(validMoves)):
                        if move == validMoves[i]:
                            move = validMoves[i] #if the move is valid, get the move from the valid moves list
                            if move.pawnPromotion:
                                promoteChoice = getPromotionChoice(screen)
                                move.promoteTo = promoteChoice
                            gs.makeMove(move) #make the move
                            moveMade = True
                            sqSelected = () #reset the square
                            playerClicks = [] #reset the player clicks
                    if not moveMade:
                        playerClicks = [sqSelected] #if the move is not valid, reset the player clicks
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    gs.undoMove()
                    moveMade = True
        if moveMade:
            validMoves = gs.getValidMoves()
            # Debug: Check why castling isn't allowed
            print("Valid moves:")
            for move in validMoves:
                print(move.getNotation(), "castle" if move.castle else "")
            print("Castling Rights: wks =", gs.currentCastlingRights.wks, ", wqs =", gs.currentCastlingRights.wqs)
            print("Square f1 under attack:", gs.squareUnderAttack(7, 5))
            print("Square g1 under attack:", gs.squareUnderAttack(7, 6))
            print("King location:", gs.whiteKingLocation)
            moveMade = False       
        drawGameState(screen, gs)
        clock.tick(Max_FPS)
        pygame.display.flip() #update the display
def getPromotionChoice(screen):
    font = pygame.font.SysFont("Arial", 24)
    options = ["Q", "R", "B", "N"]
    rects = []
    prompt = font.render("Promote to:", True, pygame.Color("black"))
    screen.blit(prompt, (Width // 2 - 60, Height // 2 - 100))

    for i, piece in enumerate(options):
        rect = pygame.Rect(Width // 2 - 60 + i * 40, Height // 2 - 50, 32, 32)
        pygame.draw.rect(screen, pygame.Color("light gray"), rect)
        text = font.render(piece, True, pygame.Color("black"))
        screen.blit(text, (rect.x + 6, rect.y + 5))
        rects.append((rect, piece))

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                for rect, piece in rects:
                    if rect.collidepoint(pos):
                        return piece


def drawGameState(screen, gs):      #responsible for drawing the current game state on the screen
    drawBoard(screen)               #draws the squares on the board
    drawPieces(screen, gs.board)     #draw pieces on those squares

def drawBoard(screen):           #draws the squares on the board
    colors = [pygame.Color("white"), pygame.Color("dark green")]
    for r in range(Dimension):
        for c in range(Dimension):
            color = colors[((r+c)%2)]
            pygame.draw.rect(screen, color, pygame.Rect(c*SqSize, r*SqSize, SqSize, SqSize))
def drawPieces(screen, board):
    for r in range(Dimension):
        for c in range(Dimension):
            piece = board[r][c]
            if piece != "--": #if the square is not empty
                screen.blit(Images[piece], pygame.Rect(c*SqSize, r*SqSize, SqSize, SqSize)) #draw the piece on the square
if __name__ == "__main__":
    #run the main function only if this file is executed
    #if this file is imported, the main function will not be executed
    main()



