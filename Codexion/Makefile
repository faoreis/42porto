NAME = codexion

CC = cc
CFLAGS = -Wall -Wextra -Werror -pthread -I.

HEADER	= codexion.h

SRC = main.c \
		utils/parser.c \
		utils/utils.c \
		utils/heap.c \
		utils/heap_utils.c \
		utils/init.c \
		utils/init_utils.c \
		utils/cleanup.c \
		utils/time.c \
		utils/log.c \
		utils/coder.c \
		utils/threads.c \
		utils/dongle.c \
		utils/dongle_utils.c \
		utils/monitor.c

OBJS = $(SRC:.c=.o)

all: $(NAME)

$(NAME): $(OBJS)
	$(CC) $(CFLAGS) -o $(NAME) $(OBJS)

%.o: %.c $(HEADER)
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS)

fclean: clean
	rm -f $(NAME)

re: fclean all

.PHONY: all clean fclean re